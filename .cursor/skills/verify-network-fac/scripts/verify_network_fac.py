#!/usr/bin/env python3
import argparse
import base64
import configparser
import datetime
import json
import os
import pathlib
import re
import socket
import sys
import time
import urllib.error
import urllib.request
from collections.abc import Callable
from dataclasses import dataclass, field, replace

sys.dont_write_bytecode = True

COMPUTE_ID = "vm"
FRR_TEMPLATE_ID = "3b7f41b3-6b51-4116-9884-7fc5a22b8114"
VPCS_TEMPLATE_ID = "19021f99-e36f-394d-b4a1-8aaa902ab9cc"
REPO_ROOT = pathlib.Path(__file__).resolve().parents[4]
DEFAULT_REPORT_FILE = REPO_ROOT / "artifacts" / "verification-report.md"
MIN_NODE_DISTANCE = 80
OSPF_DISTANCE = 110
FULL_STATE = "Full/-"
PING_COUNT = 3
CELL_LIMIT = 300


@dataclass(frozen=True)
class TemplateSpec:
    template_id: str
    node_type: str
    needs_compute_id: bool


FRR_TEMPLATE = TemplateSpec(FRR_TEMPLATE_ID, "docker", False)
VPCS_TEMPLATE = TemplateSpec(VPCS_TEMPLATE_ID, "vpcs", True)


@dataclass(frozen=True)
class RouterSpec:
    name: str
    pc_name: str
    router_id: str
    loopback: str
    lan_subnet: str
    lan_address: str
    gateway: str
    pc_ip: str
    position: tuple[int, int]
    pc_position: tuple[int, int]


def router_spec(index: int, position: tuple[int, int], pc_position: tuple[int, int]) -> RouterSpec:
    router_id = ".".join([str(index)] * 4)
    lan = f"192.168.{index}"
    return RouterSpec(
        name=f"R{index}",
        pc_name=f"PC{index}",
        router_id=router_id,
        loopback=f"{router_id}/32",
        lan_subnet=f"{lan}.0/24",
        lan_address=f"{lan}.1/24",
        gateway=f"{lan}.1",
        pc_ip=f"{lan}.2",
        position=position,
        pc_position=pc_position,
    )


ROUTERS = (
    router_spec(1, (0, -220), (0, -370)),
    router_spec(2, (-160, 40), (-160, 200)),
    router_spec(3, (160, 40), (160, 200)),
    router_spec(4, (-420, 40), (-420, 200)),
    router_spec(5, (-680, -160), (-860, -160)),
    router_spec(6, (-680, 220), (-860, 220)),
    router_spec(7, (420, 40), (420, 200)),
    router_spec(8, (680, -160), (860, -160)),
    router_spec(9, (680, 220), (860, 220)),
)
ROUTER_BY_NAME = {router.name: router for router in ROUTERS}
LAN_SUBNETS = tuple(router.lan_subnet for router in ROUTERS)


@dataclass(frozen=True)
class WanEnd:
    router: str
    eth: int
    address: str

    @property
    def ip(self) -> str:
        return self.address.split("/")[0]


@dataclass(frozen=True)
class WanLinkSpec:
    a: WanEnd
    b: WanEnd
    subnet: str

    @property
    def pair(self) -> tuple[str, str]:
        return self.a.router, self.b.router


def wan_link(low: int, low_eth: int, high: int, high_eth: int) -> WanLinkSpec:
    net = f"10.0.{low}{high}"
    return WanLinkSpec(
        WanEnd(f"R{low}", low_eth, f"{net}.1/30"),
        WanEnd(f"R{high}", high_eth, f"{net}.2/30"),
        f"{net}.0/30",
    )


WAN_LINKS = (
    wan_link(1, 1, 2, 1),
    wan_link(1, 2, 3, 1),
    wan_link(2, 2, 3, 2),
    wan_link(2, 3, 4, 3),
    wan_link(4, 1, 5, 1),
    wan_link(4, 2, 6, 1),
    wan_link(5, 2, 6, 2),
    wan_link(3, 3, 7, 3),
    wan_link(7, 1, 8, 1),
    wan_link(7, 2, 9, 1),
    wan_link(8, 2, 9, 2),
)


@dataclass(frozen=True)
class InterfaceRole:
    network_type: str | None
    cost: int
    passive: bool
    ospf_lines: tuple[str, ...]
    no_shutdown: bool


LOOPBACK_ROLE = InterfaceRole("LOOPBACK", 0, False, (), False)
LAN_ROLE = InterfaceRole(None, 10, True, ("ip ospf passive",), True)
WAN_ROLE = InterfaceRole("POINTOPOINT", 10, False, ("ip ospf network point-to-point",), True)


@dataclass(frozen=True)
class InterfaceSpec:
    name: str
    address: str
    network: str
    area: int
    role: InterfaceRole


def wan_ports(router_name: str) -> list[tuple[WanEnd, WanEnd, WanLinkSpec]]:
    ports = [(link.a, link.b, link) for link in WAN_LINKS if link.a.router == router_name]
    ports += [(link.b, link.a, link) for link in WAN_LINKS if link.b.router == router_name]
    return sorted(ports, key=lambda port: port[0].eth)


def expected_neighbor_ids(router_name: str) -> set[str]:
    return {ROUTER_BY_NAME[peer.router].router_id for _, peer, _ in wan_ports(router_name)}


EXPECTED_ADJACENCIES = sum(len(wan_ports(router.name)) for router in ROUTERS)


def area_id(value: object) -> str:
    text = str(value)
    return f"0.0.0.{text}" if text.isdigit() else text


BACKBONE = area_id(0)


@dataclass(frozen=True)
class NodeSpec:
    name: str
    template: TemplateSpec
    x: int
    y: int


NODES = (
    *(NodeSpec(router.name, FRR_TEMPLATE, *router.position) for router in ROUTERS),
    *(NodeSpec(router.pc_name, VPCS_TEMPLATE, *router.pc_position) for router in ROUTERS),
)
NODE_NAMES = tuple(spec.name for spec in NODES)

Endpoint = tuple[str, int, int]
LINKS: tuple[frozenset[Endpoint], ...] = (
    *(frozenset({(router.name, 0, 0), (router.pc_name, 0, 0)}) for router in ROUTERS),
    *(frozenset({(link.a.router, link.a.eth, 0), (link.b.router, link.b.eth, 0)}) for link in WAN_LINKS),
)


@dataclass(frozen=True)
class CanvasZoneSpec:
    label: str
    x0: int
    y0: int
    x1: int
    y1: int
    fill: str
    stroke: str


def zone_drawings(zone: CanvasZoneSpec) -> tuple[dict, dict]:
    width, height = zone.x1 - zone.x0, zone.y1 - zone.y0
    rect = (
        f'<svg width="{width}" height="{height}"><rect width="{width}" height="{height}" '
        f'fill="{zone.fill}" fill-opacity="0.5" stroke="{zone.stroke}" stroke-width="2"/></svg>'
    )
    text_width = 12 * len(zone.label) + 16
    text = (
        f'<svg width="{text_width}" height="32"><text x="4" y="22" font-family="Arial" font-size="18" '
        f'font-weight="bold" fill="{zone.stroke}">{zone.label}</text></svg>'
    )
    return (
        {"x": zone.x0, "y": zone.y0, "z": -1, "rotation": 0, "svg": rect},
        {"x": zone.x0 + 16, "y": zone.y0 + 8, "z": 2, "rotation": 0, "svg": text},
    )


@dataclass(frozen=True)
class VariantSpec:
    key: str
    title: str
    project_name: str
    default_project_id: str
    home_areas: dict[str, int]
    link_areas: dict[tuple[str, str], int]
    zones: tuple[CanvasZoneSpec, ...]

    @property
    def project_dir(self) -> pathlib.Path:
        return REPO_ROOT / self.project_name

    @property
    def gns3_file(self) -> pathlib.Path:
        return self.project_dir / f"{self.project_name}.gns3"

    @property
    def multi_area(self) -> bool:
        return len({*self.home_areas.values(), *self.link_areas.values()}) > 1

    @property
    def drawings(self) -> tuple[dict, ...]:
        return tuple(drawing for zone in self.zones for drawing in zone_drawings(zone))


VARIANTS = {
    "multi": VariantSpec(
        key="multi",
        title="Multi-Area OSPF",
        project_name="network_fac",
        default_project_id="c3207814-8c82-45bd-a0e9-b0f87678e8c0",
        home_areas={"R1": 0, "R2": 0, "R3": 0, "R4": 1, "R5": 1, "R6": 1, "R7": 2, "R8": 2, "R9": 2},
        link_areas={
            ("R1", "R2"): 0,
            ("R1", "R3"): 0,
            ("R2", "R3"): 0,
            ("R2", "R4"): 1,
            ("R4", "R5"): 1,
            ("R4", "R6"): 1,
            ("R5", "R6"): 1,
            ("R3", "R7"): 2,
            ("R7", "R8"): 2,
            ("R7", "R9"): 2,
            ("R8", "R9"): 2,
        },
        zones=(
            CanvasZoneSpec("Area 1", -920, -240, -330, 320, "#dae8fc", "#6c8ebf"),
            CanvasZoneSpec("Area 0 (Backbone)", -250, -430, 310, 300, "#fff2cc", "#d6b656"),
            CanvasZoneSpec("Area 2", 330, -240, 960, 320, "#d5e8d4", "#82b366"),
        ),
    ),
    "single": VariantSpec(
        key="single",
        title="Single-Area OSPF",
        project_name="network_fac_single",
        default_project_id="698f2316-d91b-43ab-b57f-6f6c20033570",
        home_areas=dict.fromkeys(ROUTER_BY_NAME, 0),
        link_areas=dict.fromkeys((link.pair for link in WAN_LINKS), 0),
        zones=(CanvasZoneSpec("Area 0 (Single-Area OSPF)", -920, -430, 960, 320, "#fff2cc", "#d6b656"),),
    ),
}


def router_interfaces(router: RouterSpec, variant: VariantSpec) -> tuple[InterfaceSpec, ...]:
    home = variant.home_areas[router.name]
    return (
        InterfaceSpec("lo", router.loopback, router.loopback, home, LOOPBACK_ROLE),
        InterfaceSpec("eth0", router.lan_address, router.lan_subnet, home, LAN_ROLE),
        *(
            InterfaceSpec(f"eth{local.eth}", local.address, link.subnet, variant.link_areas[link.pair], WAN_ROLE)
            for local, _, link in wan_ports(router.name)
        ),
    )


def router_areas(router: RouterSpec, variant: VariantSpec) -> set[str]:
    return {area_id(spec.area) for spec in router_interfaces(router, variant)}


SHOW_COMMANDS = (
    "show ip ospf neighbor",
    "show ip route ospf",
    "show ip ospf route",
    "show ip ospf interface",
    "show ip ospf",
    "show ip ospf database",
)
SHOWCASE_ROUTER = "R2"
SHOWCASE_ORDER = (SHOWCASE_ROUTER, "R3", "R1", "R4", "R5", "R6", "R7", "R8", "R9")
SHOWCASE_CAPTURES = ("show ip ospf", "show ip ospf neighbor", "show ip ospf database", "show ip ospf route")
FAR_LAN = ROUTER_BY_NAME["R9"].lan_subnet
PING_PLAN = tuple(
    (source.pc_name, target.pc_ip)
    for index, source in enumerate(ROUTERS)
    for target in ROUTERS[index + 1 :]
)
LAN_SAMPLE_PINGS = (
    ("PC1", ROUTER_BY_NAME["R9"].pc_ip),
    ("PC4", ROUTER_BY_NAME["R9"].pc_ip),
)
PERSISTENCE_PINGS = (*LAN_SAMPLE_PINGS, ("PC9", ROUTER_BY_NAME["R4"].pc_ip))


@dataclass(frozen=True)
class RouteExpectation:
    prefix: str
    metric: int
    nexthop: str
    interface: str


PRIMARY_LINK = WAN_LINKS[0]
BACKUP_LINK = WAN_LINKS[1]
FAILOVER_ROUTER = ROUTER_BY_NAME[PRIMARY_LINK.a.router]
FAILOVER_PEER = ROUTER_BY_NAME[PRIMARY_LINK.b.router]
DIRECT_ROUTE = RouteExpectation(FAILOVER_PEER.lan_subnet, 20, PRIMARY_LINK.b.ip, f"eth{PRIMARY_LINK.a.eth}")
BACKUP_ROUTE = RouteExpectation(FAILOVER_PEER.lan_subnet, 30, BACKUP_LINK.b.ip, f"eth{BACKUP_LINK.a.eth}")
FAILOVER_TIMEOUT = 20
RECOVERY_TIMEOUT = 35
PERSISTENCE_TIMEOUT = 90


class Gns3Error(Exception):
    pass


class ConsoleError(Exception):
    pass


CONSOLE_FAILURES = (OSError, ConsoleError)


@dataclass(frozen=True)
class Gns3:
    url: str
    authorization: str | None
    read_only: bool

    def call(self, method: str, path: str, body: object = None, timeout: float = 120) -> object:
        if self.read_only and method != "GET":
            raise Gns3Error(f"refusing {method} {path} in read-only mode")
        headers = {"Content-Type": "application/json"}
        if self.authorization:
            headers["Authorization"] = self.authorization
        data = None if body is None else json.dumps(body).encode()
        request = urllib.request.Request(self.url + path, data=data, headers=headers, method=method)
        try:
            with urllib.request.urlopen(request, timeout=timeout) as response:
                payload = response.read()
        except urllib.error.HTTPError as error:
            detail = error.read().decode(errors="replace")[:400]
            raise Gns3Error(f"{method} {path} returned {error.code}: {detail}") from error
        except OSError as error:
            raise Gns3Error(f"{method} {path} failed: {error}") from error
        return json.loads(payload) if payload.strip() else None

    def project(self, project_id: str) -> dict:
        return self.call("GET", f"/v2/projects/{project_id}")

    def nodes(self, project_id: str) -> list[dict]:
        return self.call("GET", f"/v2/projects/{project_id}/nodes")

    def links(self, project_id: str) -> list[dict]:
        return self.call("GET", f"/v2/projects/{project_id}/links")

    def drawings(self, project_id: str) -> list[dict]:
        return self.call("GET", f"/v2/projects/{project_id}/drawings")


def connect(read_only: bool) -> Gns3:
    ini = configparser.ConfigParser(interpolation=None)
    ini.read(pathlib.Path(os.environ.get("APPDATA", "")) / "GNS3" / "2.2" / "gns3_server.ini", encoding="utf-8")
    server = ini["Server"] if ini.has_section("Server") else {}
    host = server.get("host", "localhost")
    if host in ("", "0.0.0.0", "::"):
        host = "localhost"
    url = os.environ.get("GNS3_SERVER_URL") or f"{server.get('protocol', 'http')}://{host}:{server.get('port', '3080')}"
    user = os.environ.get("GNS3_USERNAME") or server.get("user", "")
    password = os.environ.get("GNS3_PASSWORD") or server.get("password", "")
    authorization = None
    if user and password:
        authorization = "Basic " + base64.b64encode(f"{user}:{password}".encode()).decode()
    return Gns3(url.rstrip("/"), authorization, read_only)


IAC, SB, SE, WILL, WONT, DO, DONT = 255, 250, 240, 251, 252, 253, 254
ANSI_ESCAPE = re.compile(r"\x1b\[[0-9;?]*[A-Za-z]|\x1b[=>]")
FRR_LOG_LINE = re.compile(r"[a-z]+\[\d+\]: \[[0-9A-Z]+-[0-9A-Z]+\][^\n]*\n?")
PROMPT_LINE = re.compile(r"[A-Za-z0-9_.-]+(?:\([^)]+\))?[#>]")


def parse_telnet(data: bytes) -> tuple[bytes, bytes, bytes]:
    text, reply, index = bytearray(), bytearray(), 0
    while index < len(data):
        byte = data[index]
        if byte != IAC:
            text.append(byte)
            index += 1
            continue
        if index + 1 >= len(data):
            break
        command = data[index + 1]
        if command == IAC:
            text.append(IAC)
            index += 2
        elif command in (WILL, WONT, DO, DONT):
            if index + 2 >= len(data):
                break
            if command == DO:
                reply += bytes([IAC, WONT, data[index + 2]])
            elif command == WILL:
                reply += bytes([IAC, DONT, data[index + 2]])
            index += 3
        elif command == SB:
            end = data.find(bytes([IAC, SE]), index + 2)
            if end < 0:
                break
            index = end + 2
        else:
            index += 2
    return bytes(text), bytes(reply), data[index:]


def clean(text: str) -> str:
    text = ANSI_ESCAPE.sub("", text).replace("\r", "").replace("=\n>", "")
    return FRR_LOG_LINE.sub("", text)


def cli_block(output: str, command: str) -> str:
    lines = output.strip().splitlines()
    if lines and lines[0].strip().endswith(command):
        lines = lines[1:]
    if lines and PROMPT_LINE.fullmatch(lines[-1].strip()):
        lines = lines[:-1]
    return "\n".join(lines).strip()


@dataclass(frozen=True)
class Dialect:
    prompt: re.Pattern[str]
    eol: bytes


FRR_DIALECT = Dialect(re.compile(r"(?:^|\n)[A-Za-z0-9_.-]+(?:\([^)]+\))?#\s*$"), b"\r")
VPCS_DIALECT = Dialect(re.compile(r"(?:^|\n)PC\d+>\s*$"), b"\r\n")


class Console:
    def __init__(self, host: str, port: int, dialect: Dialect, timeout: float = 10):
        self.dialect = dialect
        self.pending = b""
        self.sock = socket.create_connection((host, port), timeout=timeout)
        try:
            prompt = self.run("", timeout).rstrip().rsplit("\n", 1)[-1]
            if dialect is FRR_DIALECT:
                if "(" in prompt:
                    self.run("end", timeout)
                self.run("terminal length 0", timeout)
        except BaseException:
            self.sock.close()
            raise

    def run(self, command: str, timeout: float = 20) -> str:
        self._drain()
        self.sock.sendall(command.encode() + self.dialect.eol)
        echo = command[:32]
        deadline = time.monotonic() + timeout
        raw = ""
        while True:
            text = clean(raw)
            if not echo:
                if self.dialect.prompt.search(text):
                    return text
            elif echo in text:
                pos = text.find(echo)
                if self.dialect.prompt.search(text[pos + len(echo) :]):
                    return text[pos:]
            remaining = deadline - time.monotonic()
            if remaining <= 0:
                raise ConsoleError(f"no prompt after {command!r}: {text[-200:]!r}")
            self.sock.settimeout(min(remaining, 1.0))
            try:
                chunk = self.sock.recv(65536)
            except TimeoutError:
                continue
            if not chunk:
                raise ConsoleError(f"console closed during {command!r}")
            raw += self._decode(chunk)

    def close(self) -> None:
        self.sock.close()

    def _drain(self) -> None:
        self.sock.setblocking(False)
        try:
            while chunk := self.sock.recv(65536):
                self._decode(chunk)
        except BlockingIOError:
            pass
        finally:
            self.sock.settimeout(1.0)

    def _decode(self, chunk: bytes) -> str:
        data, reply, self.pending = parse_telnet(self.pending + chunk)
        if reply:
            self.sock.sendall(reply)
        return data.decode("utf-8", errors="replace")


def extract_json(output: str) -> dict:
    start, end = output.find("{"), output.rfind("}")
    if start < 0 or end < start:
        raise ConsoleError(f"no JSON object in {output[:160]!r}")
    try:
        return json.loads(output[start : end + 1])
    except json.JSONDecodeError as error:
        raise ConsoleError(f"invalid JSON: {error}") from error


class Consoles:
    def __init__(self, nodes: list[dict]):
        self.nodes = {node["name"]: node for node in nodes}
        self.sessions: dict[str, Console] = {}

    def __enter__(self) -> "Consoles":
        return self

    def __exit__(self, *_: object) -> None:
        self.close()

    def session(self, name: str) -> Console:
        if name not in self.sessions:
            node = self.nodes.get(name)
            if node is None:
                raise ConsoleError(f"{name} is not in the project")
            if node["status"] != "started":
                raise ConsoleError(f"{name} is {node['status']}")
            dialect = FRR_DIALECT if node["node_type"] == FRR_TEMPLATE.node_type else VPCS_DIALECT
            self.sessions[name] = Console(node["console_host"], node["console"], dialect)
        return self.sessions[name]

    def run(self, name: str, command: str, timeout: float = 20) -> str:
        try:
            return self.session(name).run(command, timeout)
        except CONSOLE_FAILURES:
            self.drop(name)
            raise

    def run_json(self, name: str, command: str) -> dict:
        return extract_json(self.run(name, command))

    def drop(self, name: str) -> None:
        session = self.sessions.pop(name, None)
        if session:
            session.close()

    def close(self) -> None:
        for name in list(self.sessions):
            self.drop(name)


def now() -> str:
    return datetime.datetime.now().astimezone().isoformat(timespec="seconds")


@dataclass
class Evidence:
    feature: str
    checks: list[dict] = field(default_factory=list)
    data: dict[str, object] = field(default_factory=dict)
    captures: dict[str, str] = field(default_factory=dict)

    def check(self, name: str, ok: object, detail: object = None) -> bool:
        self.checks.append({"check": name, "ok": bool(ok), "detail": detail})
        return bool(ok)

    @property
    def ok(self) -> bool:
        return bool(self.checks) and all(check["ok"] for check in self.checks)

    @property
    def passed(self) -> int:
        return sum(check["ok"] for check in self.checks)


def poll(probe, timeout: float, interval: float = 1.0) -> tuple[bool, object, float]:
    started = time.monotonic()
    while True:
        try:
            ok, observation = probe()
        except CONSOLE_FAILURES as error:
            ok, observation = False, f"error: {error}"
        elapsed = round(time.monotonic() - started, 1)
        if ok or elapsed >= timeout:
            return ok, observation, elapsed
        time.sleep(interval)


def neighbor_problems(router: RouterSpec, data: dict) -> tuple[int, list[str]]:
    actual = data.get("neighbors", {})
    expected = expected_neighbor_ids(router.name)
    full, problems = 0, []
    for neighbor_id in sorted(expected):
        states = [entry.get("nbrState") for entry in actual.get(neighbor_id, [])]
        if FULL_STATE in states:
            full += 1
        else:
            problems.append(f"{neighbor_id} {states or 'absent'}")
    problems += [f"unexpected neighbor {neighbor_id}" for neighbor_id in sorted(set(actual) - expected)]
    return full, problems


def selected_route(data: dict, prefix: str) -> dict | None:
    entries = data.get(prefix) or []
    return next((entry for entry in entries if entry.get("selected") or entry.get("installed")), entries[0] if entries else None)


def describe_route(entry: object) -> str:
    if not isinstance(entry, dict):
        return str(entry or "missing")
    hop = next((hop for hop in entry.get("nexthops", []) if hop.get("ip")), {})
    return f"[{entry.get('distance')}/{entry.get('metric')}] via {hop.get('ip')} {hop.get('interfaceName')}"


def route_problems(router: RouterSpec, data: dict) -> list[str]:
    problems = []
    for prefix in LAN_SUBNETS:
        entry = selected_route(data, prefix)
        if entry is None:
            problems.append(f"{prefix} missing")
            continue
        if entry.get("distance") != OSPF_DISTANCE:
            problems.append(f"{prefix} distance {entry.get('distance')}")
        hops = entry.get("nexthops", [])
        if prefix == router.lan_subnet:
            local = any(hop.get("directlyConnected") and hop.get("interfaceName") == "eth0" for hop in hops)
            if entry.get("metric") != LAN_ROLE.cost or not local:
                problems.append(f"{prefix} local route metric {entry.get('metric')} hops {hops}")
        elif not entry.get("installed") or not any(hop.get("ip") and hop.get("interfaceName") for hop in hops):
            problems.append(f"{prefix} not installed with a next hop")
    return problems


def interface_problems(router: RouterSpec, variant: VariantSpec, data: dict) -> list[str]:
    actual = data.get("interfaces", {})
    problems = []
    for spec in router_interfaces(router, variant):
        info = actual.get(spec.name)
        if info is None:
            problems.append(f"{spec.name} not running OSPF")
            continue
        role = spec.role
        if not info.get("ifUp"):
            problems.append(f"{spec.name} is down")
        if area_id(info.get("area", "")) != area_id(spec.area):
            problems.append(f"{spec.name} area {info.get('area')}")
        if info.get("cost") != role.cost:
            problems.append(f"{spec.name} cost {info.get('cost')}")
        if role.network_type and info.get("networkType") != role.network_type:
            problems.append(f"{spec.name} network type {info.get('networkType')}")
        if role.passive and not info.get("timerPassiveIface"):
            problems.append(f"{spec.name} is not passive")
    return problems


def areas_by_id(data: dict) -> dict[str, dict]:
    return {area_id(key): value for key, value in data.get("areas", {}).items()}


def process_problems(router: RouterSpec, variant: VariantSpec, data: dict) -> list[str]:
    areas = router_areas(router, variant)
    problems = []
    if data.get("routerId") != router.router_id:
        problems.append(f"routerId {data.get('routerId')}")
    if data.get("attachedAreaCounter") != len(areas):
        problems.append(f"attachedAreaCounter {data.get('attachedAreaCounter')}")
    if set(areas_by_id(data)) != areas:
        problems.append(f"areas {sorted(areas_by_id(data))}")
    return problems


def lsdb_problems(router: RouterSpec, variant: VariantSpec, data: dict) -> list[str]:
    areas = areas_by_id(data)
    problems = []
    for aid in sorted(router_areas(router, variant)):
        area = areas.get(aid)
        if area is None:
            problems.append(f"area {aid} missing")
            continue
        expected = {peer.router_id for peer in ROUTERS if aid in router_areas(peer, variant)}
        advertised = {str(lsa.get("advertisedRouter")) for lsa in area.get("routerLinkStates", [])}
        if advertised != expected:
            problems.append(f"area {aid} router LSAs from {sorted(advertised)}")
        summaries = len(area.get("summaryLinkStates", []))
        if (summaries > 0) != variant.multi_area:
            problems.append(f"area {aid} has {summaries} summary LSAs")
    return problems


def route_matches(data: dict, expected: RouteExpectation) -> bool:
    entry = selected_route(data, expected.prefix)
    return (
        entry is not None
        and entry.get("distance") == OSPF_DISTANCE
        and entry.get("metric") == expected.metric
        and any(
            hop.get("ip") == expected.nexthop and hop.get("interfaceName") == expected.interface
            for hop in entry.get("nexthops", [])
        )
    )


def router_blocks(router: RouterSpec, variant: VariantSpec) -> dict[str, tuple[str, ...]]:
    interfaces = router_interfaces(router, variant)
    blocks = {f"interface {spec.name}": (f"ip address {spec.address}", *spec.role.ospf_lines) for spec in interfaces}
    blocks["router ospf"] = (
        f"ospf router-id {router.router_id}",
        *(f"network {spec.network} area {spec.area}" for spec in interfaces),
    )
    return blocks


def parse_running_config(text: str) -> dict[str, set[str]]:
    blocks: dict[str, set[str]] = {"": set()}
    current = ""
    for line in text.splitlines():
        if not line.strip() or line.startswith("!"):
            continue
        if line.startswith(" "):
            blocks.setdefault(current, set()).add(line.strip())
        else:
            current = line.strip()
            blocks[""].add(current)
    return blocks


MANAGED_PREFIXES = ("ip address ", "network ", "ospf router-id ")


def stray_lines(router: RouterSpec, variant: VariantSpec, running: dict[str, set[str]]) -> dict[str, list[str]]:
    stray = {}
    for header, lines in router_blocks(router, variant).items():
        extra = sorted(line for line in running.get(header, ()) if line.startswith(MANAGED_PREFIXES) and line not in lines)
        if extra:
            stray[header] = extra
    return stray


def router_commands(router: RouterSpec, variant: VariantSpec, stray: dict[str, list[str]]) -> list[str]:
    blocks = router_blocks(router, variant)
    commands = ["configure terminal", f"hostname {router.name}"]
    for spec in router_interfaces(router, variant):
        header = f"interface {spec.name}"
        commands += [header, *(f"no {line}" for line in stray.get(header, ())), *blocks[header]]
        if spec.role.no_shutdown:
            commands.append("no shutdown")
        commands.append("exit")
    commands += ["router ospf", *(f"no {line}" for line in stray.get("router ospf", ())), *blocks["router ospf"]]
    commands += ["exit", "end", "write memory"]
    if any(line.startswith("ospf router-id ") for line in stray.get("router ospf", ())):
        commands.append("clear ip ospf process")
    return commands


def running_config_problems(router: RouterSpec, variant: VariantSpec, text: str) -> list[str]:
    running = parse_running_config(text)
    problems = [] if f"hostname {router.name}" in running[""] else [f"hostname {router.name} missing"]
    for header, lines in router_blocks(router, variant).items():
        problems += [f"{header}: {line} missing" for line in lines if line not in running.get(header, set())]
    return problems


def pc_commands(router: RouterSpec) -> list[str]:
    return [f"ip {router.pc_ip}/24 {router.gateway}", "save"]


def pc_config_ok(router: RouterSpec, output: str) -> bool:
    address = re.search(rf"IP/MASK\s*:\s*{re.escape(router.pc_ip)}/24\b", output)
    gateway = re.search(rf"GATEWAY\s*:\s*{re.escape(router.gateway)}\b", output)
    return bool(address and gateway)


def ping_command(target: str) -> str:
    return f"ping {target} -c {PING_COUNT}"


def ping_replies(output: str, target: str) -> int:
    return len(re.findall(rf"\bbytes from {re.escape(target)}\s+icmp_seq=", output))


def loss_percent(sent: int, received: int) -> int:
    return round(100 * (sent - received) / sent)


def link_key(link: dict, names: dict[str, str]) -> frozenset[Endpoint]:
    return frozenset(
        (names.get(end["node_id"], end["node_id"]), end["adapter_number"], end["port_number"]) for end in link["nodes"]
    )


def plan_project(project: dict) -> dict:
    return {
        "project_id": project["project_id"],
        "status": project["status"],
        "open": project["status"] != "opened",
        "set_show_interface_labels": not project.get("show_interface_labels"),
    }


def plan_nodes(nodes: list[dict]) -> dict:
    by_name = {node["name"]: node for node in nodes}
    spare = [node for node in nodes if node["name"] not in NODE_NAMES]
    plan = {"create": [], "rename": [], "move": [], "unexpected": []}
    for spec in NODES:
        node = by_name.get(spec.name)
        if node is None:
            orphan = next((n for n in spare if n["template_id"] == spec.template.template_id), None)
            if orphan is None:
                plan["create"].append(spec.name)
                continue
            spare.remove(orphan)
            plan["rename"].append({"node_id": orphan["node_id"], "from": orphan["name"], "to": spec.name})
        elif (node["x"], node["y"]) != (spec.x, spec.y):
            plan["move"].append({"node_id": node["node_id"], "name": spec.name, "from": [node["x"], node["y"]], "to": [spec.x, spec.y]})
    plan["unexpected"] = sorted(node["name"] for node in spare)
    return plan


def plan_links(links: list[dict], nodes: list[dict]) -> dict:
    names = {node["node_id"]: node["name"] for node in nodes}
    seen: set[frozenset[Endpoint]] = set()
    plan = {"delete": [], "create": [], "repair": []}
    for link in links:
        key = link_key(link, names)
        entry = {"link_id": link["link_id"], "endpoints": sorted(key)}
        if key not in LINKS or key in seen:
            plan["delete"].append(entry)
            continue
        seen.add(key)
        if link.get("suspend") or link.get("filters"):
            plan["repair"].append({**entry, "suspend": link.get("suspend"), "filters": link.get("filters")})
    plan["create"] = [sorted(key) for key in LINKS if key not in seen]
    return plan


def drawing_key(drawing: dict) -> tuple:
    return (drawing["x"], drawing["y"], drawing["z"], drawing.get("rotation", 0), drawing["svg"])


def plan_drawings(drawings: list[dict], variant: VariantSpec) -> dict:
    wanted = [drawing_key(drawing) for drawing in variant.drawings]
    delete = []
    for drawing in drawings:
        key = drawing_key(drawing)
        if key in wanted:
            wanted.remove(key)
        else:
            delete.append(drawing["drawing_id"])
    create = [drawing for drawing in variant.drawings if drawing_key(drawing) in wanted]
    return {"delete": delete, "create": create, "kept": len(variant.drawings) - len(create)}


def resolve_project(api: Gns3, variant: VariantSpec, allow_create: bool = False) -> str | None:
    named = [project for project in api.call("GET", "/v2/projects") if project["name"] == variant.project_name]
    match = next((p for p in named if p["project_id"] == variant.default_project_id), next(iter(named), None))
    if match:
        return match["project_id"]
    if api.read_only:
        return None
    if variant.gns3_file.exists():
        return api.call("POST", "/v2/projects/load", {"path": str(variant.gns3_file)}, timeout=300)["project_id"]
    if not allow_create:
        raise Gns3Error(f"{variant.project_name} is not loaded and {variant.gns3_file} is missing, run reconcile --project {variant.key}")
    body = {
        "name": variant.project_name,
        "project_id": variant.default_project_id,
        "path": str(variant.project_dir),
        "auto_close": False,
    }
    return api.call("POST", "/v2/projects", body, timeout=300)["project_id"]


def open_project(api: Gns3, project_id: str) -> dict:
    project = api.project(project_id)
    if project["status"] != "opened":
        api.call("POST", f"/v2/projects/{project_id}/open", {}, timeout=300)
    return api.project(project_id)


def create_node(api: Gns3, project_id: str, spec: NodeSpec) -> dict:
    payload = {"name": spec.name, "x": spec.x, "y": spec.y}
    if spec.template.needs_compute_id:
        payload["compute_id"] = COMPUTE_ID
    node = api.call("POST", f"/v2/projects/{project_id}/templates/{spec.template.template_id}", payload, timeout=300)
    if (node["name"], node["x"], node["y"]) != (spec.name, spec.x, spec.y):
        node = api.call("PUT", f"/v2/projects/{project_id}/nodes/{node['node_id']}", {"name": spec.name, "x": spec.x, "y": spec.y})
    return node


def apply_node_plan(api: Gns3, project_id: str, plan: dict) -> None:
    specs = {spec.name: spec for spec in NODES}
    for rename in plan["rename"]:
        spec = specs[rename["to"]]
        api.call("PUT", f"/v2/projects/{project_id}/nodes/{rename['node_id']}", {"name": spec.name, "x": spec.x, "y": spec.y})
    for move in plan["move"]:
        x, y = move["to"]
        api.call("PUT", f"/v2/projects/{project_id}/nodes/{move['node_id']}", {"x": x, "y": y})
    for name in plan["create"]:
        create_node(api, project_id, specs[name])


def apply_link_plan(api: Gns3, project_id: str, plan: dict, nodes: list[dict]) -> None:
    ids = {node["name"]: node["node_id"] for node in nodes}
    for entry in plan["delete"]:
        api.call("DELETE", f"/v2/projects/{project_id}/links/{entry['link_id']}")
    for entry in plan["repair"]:
        api.call("PUT", f"/v2/projects/{project_id}/links/{entry['link_id']}", {"suspend": False, "filters": {}})
    for endpoints in plan["create"]:
        body = [{"node_id": ids[name], "adapter_number": adapter, "port_number": port} for name, adapter, port in endpoints]
        api.call("POST", f"/v2/projects/{project_id}/links", {"nodes": body})


def apply_drawing_plan(api: Gns3, project_id: str, plan: dict) -> None:
    for drawing_id in plan["delete"]:
        api.call("DELETE", f"/v2/projects/{project_id}/drawings/{drawing_id}")
    for drawing in plan["create"]:
        api.call("POST", f"/v2/projects/{project_id}/drawings", drawing)


def wait_for_node_status(api: Gns3, project_id: str, names: list[str], target: str, timeout: float = 10) -> None:
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        statuses = {node["name"]: node["status"] for node in api.nodes(project_id)}
        if all(statuses.get(name) == target for name in names):
            return
        time.sleep(0.25)


def start_nodes(api: Gns3, project_id: str, nodes: list[dict]) -> list[str]:
    by_name = {node["name"]: node for node in nodes}
    started = []
    for name in NODE_NAMES:
        node = by_name.get(name)
        if node and node["status"] != "started":
            api.call("POST", f"/v2/projects/{project_id}/nodes/{node['node_id']}/start", {}, timeout=300)
            started.append(name)
    if started:
        wait_for_node_status(api, project_id, started, "started")
    return started


def stop_nodes(api: Gns3, project_id: str, nodes: list[dict]) -> list[str]:
    by_name = {node["name"]: node for node in nodes}
    stopped = []
    for name in NODE_NAMES:
        node = by_name.get(name)
        if node and node["status"] != "stopped":
            api.call("POST", f"/v2/projects/{project_id}/nodes/{node['node_id']}/stop", {}, timeout=300)
            stopped.append(name)
    if stopped:
        wait_for_node_status(api, project_id, stopped, "stopped")
    return stopped


def wait_for_consoles(lab: Consoles, names: tuple[str, ...], deadline: float) -> list[str]:
    pending = list(names)
    while True:
        for name in list(pending):
            try:
                lab.session(name)
            except CONSOLE_FAILURES:
                continue
            pending.remove(name)
        if not pending or time.monotonic() >= deadline:
            return pending
        time.sleep(2)


def adjacency_report(lab: Consoles) -> dict:
    full, routers_with_all_lans, problems = 0, 0, []
    for router in ROUTERS:
        try:
            data = lab.run_json(router.name, "show ip ospf neighbor json")
            routes = lab.run_json(router.name, "show ip route ospf json")
        except CONSOLE_FAILURES as error:
            problems.append(f"{router.name}: {error}")
            continue
        count, issues = neighbor_problems(router, data)
        full += count
        problems += [f"{router.name}: {issue}" for issue in issues]
        route_issues = route_problems(router, routes)
        if not route_issues:
            routers_with_all_lans += 1
        else:
            problems += [f"{router.name} route: {issue}" for issue in route_issues]
    return {
        "ready": full == EXPECTED_ADJACENCIES and routers_with_all_lans == len(ROUTERS),
        "full": full,
        "expected": EXPECTED_ADJACENCIES,
        "routers_with_all_lans": routers_with_all_lans,
        "expected_routers": len(ROUTERS),
        "problems": problems,
    }


def wait_for_adjacencies(lab: Consoles, deadline: float) -> dict:
    started = time.monotonic()
    while True:
        report = adjacency_report(lab)
        report["seconds"] = round(time.monotonic() - started, 1)
        if report["ready"] or time.monotonic() >= deadline:
            return report
        time.sleep(3)


def stalled_routers(lab: Consoles) -> list[str]:
    stalled = []
    for router in ROUTERS:
        try:
            full, _ = neighbor_problems(router, lab.run_json(router.name, "show ip ospf neighbor json"))
        except CONSOLE_FAILURES:
            full = 0
        if full < len(expected_neighbor_ids(router.name)):
            stalled.append(router.name)
    return stalled


def converge(api: Gns3, project_id: str, variant: VariantSpec, lab: Consoles, timeout: float) -> dict:
    report = wait_for_adjacencies(lab, time.monotonic() + timeout)
    if report["ready"]:
        return {"adjacencies": report, "restarted": []}
    restarted = []
    if report["full"] < EXPECTED_ADJACENCIES:
        restarted = stalled_routers(lab)
        lab.close()
        stop_nodes(api, project_id, [node for node in api.nodes(project_id) if node["name"] in restarted])
        start_nodes(api, project_id, api.nodes(project_id))
        lab.nodes = {node["name"]: node for node in api.nodes(project_id)}
        deadline = time.monotonic() + timeout
        wait_for_consoles(lab, tuple(restarted), deadline)
        report = wait_for_adjacencies(lab, deadline)
    if not report["ready"] and report["full"] >= EXPECTED_ADJACENCIES:
        for router in ROUTERS:
            if len(router_areas(router, variant)) > 1 or not variant.multi_area:
                lab.run(router.name, "clear ip ospf process")
        report = wait_for_adjacencies(lab, time.monotonic() + timeout)
    return {"adjacencies": report, "restarted": restarted}


def configure_router(lab: Consoles, router: RouterSpec, variant: VariantSpec) -> None:
    stray = stray_lines(router, variant, parse_running_config(lab.run(router.name, "show running-config")))
    errors = []
    for command in router_commands(router, variant, stray):
        output = lab.run(router.name, command, timeout=30)
        errors += [f"{command}: {line}" for line in output.splitlines() if line.startswith("%")]
    if errors:
        raise ConsoleError(f"{router.name} rejected {errors}")


def configure_pc(lab: Consoles, router: RouterSpec) -> None:
    for command in pc_commands(router):
        lab.run(router.pc_name, command, timeout=30)


def run_doctor(api: Gns3, variant: VariantSpec) -> Evidence:
    api = replace(api, read_only=True)
    ev = Evidence("doctor")
    try:
        version = api.call("GET", "/v2/version")
    except Gns3Error as error:
        ev.check("GNS3 server reachable", False, str(error))
        return ev
    compute = next((c for c in api.call("GET", "/v2/computes") if c["compute_id"] == COMPUTE_ID), None)
    ev.data.update(server_url=api.url, server_version=version.get("version"), compute_host=compute and compute.get("host"))
    ev.check("GNS3 server reachable", True, {"url": api.url, "version": version.get("version")})
    ev.check(f"compute {COMPUTE_ID} connected", compute and compute.get("connected"), compute and compute.get("host"))
    project_id = resolve_project(api, variant)
    project = api.project(project_id) if project_id else None
    detail = {"project_id": project_id, "status": project["status"]} if project else "project not loaded on GNS3 server"
    if not ev.check(f"{variant.project_name} opened", project and project["status"] == "opened", detail):
        return ev
    nodes, links = api.nodes(project_id), api.links(project_id)
    by_name = {node["name"]: node for node in nodes}
    types = {spec.name: spec.template.node_type for spec in NODES}
    missing = sorted(set(NODE_NAMES) - set(by_name))
    extra = sorted(set(by_name) - set(NODE_NAMES))
    wrong = sorted(
        name for name in NODE_NAMES
        if name in by_name and (by_name[name]["compute_id"] != COMPUTE_ID or by_name[name]["node_type"] != types[name])
    )
    ev.check(
        f"exactly the {len(NODES)} expected nodes exist on compute {COMPUTE_ID}",
        not (missing or extra or wrong),
        {"missing": missing, "extra": extra, "wrong_compute_or_type": wrong},
    )
    stopped = sorted(name for name in NODE_NAMES if by_name.get(name, {}).get("status") != "started")
    ev.check(f"all {len(NODES)} nodes started", not stopped, {"not_started": stopped})
    plan = plan_links(links, nodes)
    ev.check(
        f"exactly the {len(LINKS)} expected links exist",
        not plan["delete"] and not plan["create"],
        {"missing": plan["create"], "unexpected": plan["delete"]},
    )
    ev.check("no link is suspended or filtered", not plan["repair"], plan["repair"])
    close = []
    for index, a in enumerate(nodes):
        for b in nodes[index + 1 :]:
            distance = ((a["x"] - b["x"]) ** 2 + (a["y"] - b["y"]) ** 2) ** 0.5
            if distance < MIN_NODE_DISTANCE:
                close.append(f"{a['name']} {b['name']} {distance:.0f}px")
    ev.check(f"no two nodes closer than {MIN_NODE_DISTANCE}px", not close, close)
    with Consoles(nodes) as lab:
        router_ids = {}
        for router in ROUTERS:
            try:
                router_ids[router.name] = lab.run_json(router.name, "show ip ospf json").get("routerId")
            except CONSOLE_FAILURES as error:
                router_ids[router.name] = f"error: {error}"
        wrong_ids = {name: value for name, value in router_ids.items() if value != ROUTER_BY_NAME[name].router_id}
        ev.check(f"all {len(ROUTERS)} routers report the expected router ID", not wrong_ids, wrong_ids or router_ids)
        report = adjacency_report(lab)
        ev.check(
            f"{EXPECTED_ADJACENCIES} OSPF neighbor entries are {FULL_STATE} and all {len(ROUTERS)} routers installed {len(LAN_SUBNETS)} LAN routes",
            report["ready"],
            report,
        )
    return ev


def ping_check(lab: Consoles, ev: Evidence, source: str, target: str, label: str = "") -> tuple[int, str]:
    command = ping_command(target)
    output = lab.run(source, command, timeout=40)
    received = ping_replies(output, target)
    ev.check(
        f"{label}{source} ping {target} has 0% loss",
        received == PING_COUNT,
        {"received": received, "sent": PING_COUNT, "loss_percent": loss_percent(PING_COUNT, received)},
    )
    return received, cli_block(output, command)


def set_interface(lab: Consoles, router: str, eth: int, up: bool) -> None:
    for command in ("configure terminal", f"interface eth{eth}", "no shutdown" if up else "shutdown", "end"):
        lab.run(router, command)


def verify_ospf_routing(api: Gns3, project_id: str, variant: VariantSpec, lab: Consoles, ev: Evidence) -> None:
    summary_phrase = "lists" if variant.multi_area else "has no"
    inter_area_phrase = "has" if variant.multi_area else "has no"
    total = 0
    for name in SHOWCASE_ORDER:
        router = ROUTER_BY_NAME[name]
        areas = router_areas(router, variant)
        outputs = {command: cli_block(lab.run(name, command), command) for command in SHOW_COMMANDS}
        database_text = outputs["show ip ospf database"]
        inter_area_routes = outputs["show ip ospf route"].count("N IA ")
        abr = "This router is an ABR" in outputs["show ip ospf"]
        ev.check(f"{name} LSDB lists Router Link States", "Router Link States" in database_text)
        ev.check(f"{name} LSDB {summary_phrase} Summary Link States", ("Summary Link States" in database_text) == variant.multi_area)
        ev.check(f"{name} OSPF route table {inter_area_phrase} N IA routes", (inter_area_routes > 0) == variant.multi_area, inter_area_routes)
        ev.check(f"{name} ABR role matches {len(areas)} attached areas", abr == (len(areas) > 1), {"abr": abr})
        database = lab.run_json(name, "show ip ospf database json")
        problems = lsdb_problems(router, variant, database)
        ev.check(f"{name} LSDB router and summary LSAs match the area plan", not problems, problems)
        count, problems = neighbor_problems(router, lab.run_json(name, "show ip ospf neighbor json"))
        total += count
        ev.check(f"{name} has {len(expected_neighbor_ids(name))} {FULL_STATE} neighbors", not problems, problems)
        routes = lab.run_json(name, "show ip route ospf json")
        problems = route_problems(router, routes)
        ev.check(f"{name} has all {len(LAN_SUBNETS)} LAN routes with distance {OSPF_DISTANCE}", not problems, problems)
        problems = interface_problems(router, variant, lab.run_json(name, "show ip ospf interface json"))
        ev.check(f"{name} OSPF interfaces match role, area, and cost", not problems, problems)
        process = lab.run_json(name, "show ip ospf json")
        problems = process_problems(router, variant, process)
        ev.check(f"{name} router ID and attached area count", not problems, problems)
        if name == SHOWCASE_ROUTER:
            ev.captures.update({f"{name}# {command}": outputs[command] for command in SHOWCASE_CAPTURES})
            backbone = areas_by_id(database).get(BACKBONE, {})
            ev.data.update({
                "Attached areas": process.get("attachedAreaCounter"),
                "ABR role": "yes" if abr else "no",
                f"Area {BACKBONE} Router LSAs": len(backbone.get("routerLinkStates", [])),
                f"Type 3 Summary LSAs in Area {BACKBONE}": len(backbone.get("summaryLinkStates", [])),
                "Inter-area N IA routes": inter_area_routes,
                f"Cost to {FAR_LAN}": (selected_route(routes, FAR_LAN) or {}).get("metric"),
            })
    ev.check(f"{EXPECTED_ADJACENCIES} {FULL_STATE} adjacencies in total", total == EXPECTED_ADJACENCIES, total)


def verify_lan_reachability(api: Gns3, project_id: str, variant: VariantSpec, lab: Consoles, ev: Evidence) -> None:
    addressed = 0
    for router in ROUTERS:
        output = lab.run(router.pc_name, "show ip")
        ok = pc_config_ok(router, output)
        addressed += ev.check(
            f"{router.pc_name} uses {router.pc_ip}/24 with gateway {router.gateway}",
            ok,
            None if ok else cli_block(output, "show ip"),
        )
    ev.data["VPCS IP checks"] = f"{addressed} of {len(ROUTERS)}"
    received = 0
    for source, target in PING_PLAN:
        replies, output = ping_check(lab, ev, source, target)
        received += replies
        if (source, target) in LAN_SAMPLE_PINGS:
            ev.captures[f"{source}> {ping_command(target)}"] = output
    sent = len(PING_PLAN) * PING_COUNT
    ev.data.update({
        "LAN pairs tested": len(PING_PLAN),
        "Packets sent": sent,
        "Packets received": received,
        "Packet loss": f"{loss_percent(sent, received)}%",
    })


def verify_link_failover(api: Gns3, project_id: str, variant: VariantSpec, lab: Consoles, ev: Evidence) -> None:
    near, far, pc = PRIMARY_LINK.a, PRIMARY_LINK.b, FAILOVER_ROUTER.pc_name
    target = FAILOVER_PEER.pc_ip

    def route_probe(expected: RouteExpectation):
        def probe() -> tuple[bool, object]:
            data = lab.run_json(near.router, "show ip route ospf json")
            return route_matches(data, expected), selected_route(data, expected.prefix)
        return probe

    def recovery_probe() -> tuple[bool, object]:
        neighbors = lab.run_json(near.router, "show ip ospf neighbor json").get("neighbors", {})
        routes = lab.run_json(near.router, "show ip route ospf json")
        states = [entry.get("nbrState") for entry in neighbors.get(FAILOVER_PEER.router_id, [])]
        ok = FULL_STATE in states and route_matches(routes, DIRECT_ROUTE)
        return ok, {"neighbor": states, "route": selected_route(routes, DIRECT_ROUTE.prefix)}

    before = lab.run_json(near.router, "show ip route ospf json")
    ev.data["Baseline route"] = describe_route(selected_route(before, DIRECT_ROUTE.prefix))
    ok = ev.check(
        f"before fault {near.router} reaches {DIRECT_ROUTE.prefix} at [110/20] via {DIRECT_ROUTE.nexthop} {DIRECT_ROUTE.interface}",
        route_matches(before, DIRECT_ROUTE),
        selected_route(before, DIRECT_ROUTE.prefix),
    )
    received, _ = ping_check(lab, ev, pc, target, "before fault ")
    ev.data["Ping loss before fault"] = f"{loss_percent(PING_COUNT, received)}%"
    if not ok or received != PING_COUNT:
        return
    try:
        for end in (near, far):
            set_interface(lab, end.router, end.eth, up=False)
        converged, route, seconds = poll(route_probe(BACKUP_ROUTE), FAILOVER_TIMEOUT)
        ev.data["Failover route"] = describe_route(route)
        ev.data["Failover time (s)"] = seconds
        ev.check(
            f"after fault {near.router} reaches {BACKUP_ROUTE.prefix} at [110/30] via {BACKUP_ROUTE.nexthop} {BACKUP_ROUTE.interface}",
            converged,
            {"seconds": seconds, "route": route},
        )
        command = "show ip route ospf"
        ev.captures[f"{near.router}# {command}"] = cli_block(lab.run(near.router, command), command)
        received, _ = ping_check(lab, ev, pc, target, "during fault ")
        ev.data["Ping loss during fault"] = f"{loss_percent(PING_COUNT, received)}%"
    finally:
        for end in (near, far):
            set_interface(lab, end.router, end.eth, up=True)
        recovered, state, seconds = poll(recovery_probe, RECOVERY_TIMEOUT)
        ev.data["Recovery time (s)"] = seconds
        ev.check(
            f"after recovery {FAILOVER_PEER.router_id} is {FULL_STATE} and {DIRECT_ROUTE.prefix} is back at [110/20] via {DIRECT_ROUTE.nexthop}",
            recovered,
            {"seconds": seconds, "state": state},
        )
        received, _ = ping_check(lab, ev, pc, target, "after recovery ")
        ev.data["Ping loss after recovery"] = f"{loss_percent(PING_COUNT, received)}%"


def verify_persistence(api: Gns3, project_id: str, variant: VariantSpec, lab: Consoles, ev: Evidence) -> None:
    lab.close()
    stop_nodes(api, project_id, api.nodes(project_id))
    statuses = {node["name"]: node["status"] for node in api.nodes(project_id)}
    stopped = {name for name in NODE_NAMES if statuses.get(name) == "stopped"}
    ev.check(f"all {len(NODE_NAMES)} nodes stopped", len(stopped) == len(NODE_NAMES), statuses)
    start_nodes(api, project_id, api.nodes(project_id))
    restarted_at = time.monotonic()
    fresh_nodes = api.nodes(project_id)
    lab.nodes = {node["name"]: node for node in fresh_nodes}
    statuses = {node["name"]: node["status"] for node in fresh_nodes}
    started = {name for name in NODE_NAMES if statuses.get(name) == "started"}
    ev.check(f"all {len(NODE_NAMES)} nodes started again without config commands", len(started) == len(NODE_NAMES), statuses)
    ev.data["Nodes stopped and started"] = f"{len(stopped & started)} of {len(NODE_NAMES)}"
    deadline = restarted_at + PERSISTENCE_TIMEOUT
    pending = wait_for_consoles(lab, NODE_NAMES, deadline)
    ev.check(f"all {len(NODE_NAMES)} consoles answer after restart", not pending, pending)
    report = wait_for_adjacencies(lab, deadline)
    ev.data["Convergence time (s)"] = round(time.monotonic() - restarted_at, 1)
    ev.check(f"{EXPECTED_ADJACENCIES} {FULL_STATE} adjacencies and all LAN routes installed after restart", report["ready"], report)
    intact = 0
    for router in ROUTERS:
        problems = running_config_problems(router, variant, lab.run(router.name, "show running-config"))
        intact += ev.check(f"{router.name} running-config survived restart", not problems, problems)
    ev.data["Router configs intact"] = f"{intact} of {len(ROUTERS)}"
    kept = 0
    for router in ROUTERS:
        output = lab.run(router.pc_name, "show ip")
        kept += ev.check(f"{router.pc_name} kept {router.pc_ip}/24 with gateway {router.gateway}", pc_config_ok(router, output))
    ev.data["VPCS configs intact"] = f"{kept} of {len(ROUTERS)}"
    clean_pings = 0
    for source, target in PERSISTENCE_PINGS:
        received, _ = ping_check(lab, ev, source, target, "after restart ")
        clean_pings += received == PING_COUNT
    ev.data["Post-restart pings"] = f"{clean_pings} of {len(PERSISTENCE_PINGS)} with 0% loss"


@dataclass(frozen=True)
class VariantRun:
    variant: VariantSpec
    doctor: Evidence
    features: dict[str, Evidence]

    @property
    def ok(self) -> bool:
        return self.doctor.ok and all(ev.ok for ev in self.features.values())


def verdict(ok: bool) -> str:
    return "pass" if ok else "fail"


def column(variant: VariantSpec) -> str:
    return f"{variant.title} (`{variant.project_name}`)"


def cell(value: object) -> str:
    if value is None:
        return ""
    text = value if isinstance(value, str) else json.dumps(value, default=str)
    text = text.replace("|", "\\|").replace("\n", " ")
    return text if len(text) <= CELL_LIMIT else text[: CELL_LIMIT - 3] + "..."


def table(header: tuple[str, ...], rows: list[tuple]) -> list[str]:
    return [
        f"| {' | '.join(header)} |",
        f"|{' --- |' * len(header)}",
        *(f"| {' | '.join(cell(value) for value in row)} |" for row in rows),
        "",
    ]


def code_blocks(captures: dict[str, str]) -> list[str]:
    return [line for label, text in captures.items() for line in (f"`{label}`", "", "```text", text, "```", "")]


def metric_table(runs: list[VariantRun], feature: str) -> list[str]:
    evidence = [run.features[feature] for run in runs]
    labels = dict.fromkeys(label for ev in evidence for label in ev.data)
    rows = [(label, *(ev.data.get(label, "not measured") for ev in evidence)) for label in labels]
    return table(("Measurement", *(column(run.variant) for run in runs)), rows)


def render_ospf_routing(runs: list[VariantRun]) -> list[str]:
    roles = {"yes": f" `{SHOWCASE_ROUTER}` is an ABR.", "no": f" `{SHOWCASE_ROUTER}` is an internal router."}
    lines = []
    for run in runs:
        ev = run.features["ospf-routing"]
        lines += [
            f"## {run.variant.title} control plane ({run.variant.project_name})",
            "",
            f"`ospf-routing` passed {ev.passed} of {len(ev.checks)} checks on `R1` to `R9`.{roles.get(ev.data.get('ABR role'), '')}",
            "",
            *code_blocks(ev.captures),
        ]
    if len(runs) == len(VARIANTS):
        lines += [
            f"## Multi-Area and Single-Area comparison on {SHOWCASE_ROUTER}",
            "",
            f"The script read each value from the `{SHOWCASE_ROUTER}` console of the project in its column.",
            "",
            *metric_table(runs, "ospf-routing"),
        ]
    return lines


def render_lan_reachability(runs: list[VariantRun]) -> list[str]:
    lines = [
        "## End-to-end LAN reachability",
        "",
        f"Each project pinged {len(PING_PLAN)} distinct LAN pairs with {PING_COUNT} packets per pair.",
        "",
        *metric_table(runs, "lan-reachability"),
    ]
    for run in runs:
        captures = run.features["lan-reachability"].captures
        if captures:
            lines += [f"These sample pings ran in `{run.variant.project_name}`.", "", *code_blocks(captures)]
    return lines


def render_link_failover(runs: list[VariantRun]) -> list[str]:
    near, far = PRIMARY_LINK.a, PRIMARY_LINK.b
    lines = [
        "## Link failure convergence and recovery",
        "",
        f"Each project shut down `eth{near.eth}` on `{near.router}` and `eth{far.eth}` on `{far.router}`, and then brought both ports back up.",
        "",
        *metric_table(runs, "link-failover"),
    ]
    for run in runs:
        captures = run.features["link-failover"].captures
        if captures:
            lines += [f"`{near.router}` printed this routing table during the fault in `{run.variant.project_name}`.", "", *code_blocks(captures)]
    return lines


def render_persistence(runs: list[VariantRun]) -> list[str]:
    return [
        "## Cold restart configuration persistence",
        "",
        f"Each project stopped and started all {len(NODE_NAMES)} nodes one at a time and sent no config commands.",
        "",
        *metric_table(runs, "persistence"),
    ]


@dataclass(frozen=True)
class Feature:
    drive: Callable[[Gns3, str, VariantSpec, Consoles, Evidence], None]
    render: Callable[[list[VariantRun]], list[str]]


FEATURES = {
    "ospf-routing": Feature(verify_ospf_routing, render_ospf_routing),
    "lan-reachability": Feature(verify_lan_reachability, render_lan_reachability),
    "link-failover": Feature(verify_link_failover, render_link_failover),
    "persistence": Feature(verify_persistence, render_persistence),
}


def render_report(runs: list[VariantRun]) -> str:
    server = runs[0].doctor.data
    summary_rows = [
        (
            f"`{run.variant.project_name}`",
            run.variant.title,
            verdict(run.doctor.ok),
            f"{sum(ev.ok for ev in run.features.values())} of {len(run.features)}",
            f"{sum(ev.passed for ev in run.features.values())} of {sum(len(ev.checks) for ev in run.features.values())}",
            verdict(run.ok),
        )
        for run in runs
    ]
    doctor_rows = [
        (f"`{run.variant.project_name}`", check["check"], verdict(check["ok"]))
        for run in runs
        for check in run.doctor.checks
    ]
    lines = [
        "# OSPF verification report",
        "",
        f"The script wrote this report at {now()}.",
        f"GNS3 server `{server.get('server_url', 'unknown')}` runs version `{server.get('server_version', 'unknown')}`.",
        f"Compute `{COMPUTE_ID}` runs on host `{server.get('compute_host', 'unknown')}`.",
        "",
        "## Executive summary",
        "",
        *table(("Project", "Mode", "Doctor", "Features passed", "Checks passed", "Result"), summary_rows),
        "## Topology and health check",
        "",
        "`doctor` ran these read-only checks before the script drove each project.",
        "",
        *table(("Project", "Check", "Result"), doctor_rows),
    ]
    for name, feature in FEATURES.items():
        if name in runs[0].features:
            lines += feature.render(runs)
    failures = [
        (f"`{run.variant.project_name}`", ev.feature, check["check"], check["detail"])
        for run in runs
        for ev in (run.doctor, *run.features.values())
        for check in ev.checks
        if not check["ok"]
    ]
    if failures:
        lines += [
            "## Failed checks",
            "",
            "Each row names one failed check and the state the script observed.",
            "",
            *table(("Project", "Feature", "Check", "Detail"), failures),
        ]
    return "\n".join(lines).rstrip() + "\n"


def write_report(path: pathlib.Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_suffix(".md.tmp")
    temporary.write_text(text, encoding="utf-8", newline="\n")
    os.replace(temporary, path)


def emit(payload: dict) -> int:
    print(json.dumps(payload, indent=2, default=str))
    return 0 if payload["ok"] else 1


def selected_variants(choice: str) -> tuple[VariantSpec, ...]:
    return tuple(VARIANTS.values()) if choice == "both" else (VARIANTS[choice],)


def per_variant(variants: tuple[VariantSpec, ...], action: Callable[[VariantSpec], dict]) -> dict:
    projects = {}
    for variant in variants:
        try:
            projects[variant.project_name] = action(variant)
        except (Gns3Error, *CONSOLE_FAILURES) as error:
            projects[variant.project_name] = {"ok": False, "error": f"{type(error).__name__}: {error}"}
    return {"ok": all(result["ok"] for result in projects.values()), "projects": projects}


def plan_variant(api: Gns3, variant: VariantSpec) -> dict:
    project_id = resolve_project(api, variant)
    project = api.project(project_id) if project_id else None
    plan = {"ok": True}
    if project is None:
        plan["project"] = {
            "status": "missing_or_unloaded",
            "create_or_load": True,
            "gns3_file": variant.gns3_file.as_posix(),
            "on_disk": variant.gns3_file.exists(),
        }
    else:
        plan["project"] = plan_project(project)
    if project and project["status"] == "opened":
        nodes = api.nodes(project_id)
        statuses = {node["name"]: node["status"] for node in nodes}
        plan["nodes"] = plan_nodes(nodes)
        plan["start"] = [name for name in NODE_NAMES if statuses.get(name) != "started"]
        plan["links"] = plan_links(api.links(project_id), nodes)
        plan["drawings"] = plan_drawings(api.drawings(project_id), variant)
    else:
        plan["note"] = "node, link, and drawing plans are computed after the project opens"
    plan["router_configs"] = {router.name: router_commands(router, variant, {}) for router in ROUTERS}
    plan["vpcs_configs"] = {router.pc_name: pc_commands(router) for router in ROUTERS}
    plan["expected"] = {"nodes": len(NODES), "links": len(LINKS), "drawings": len(variant.drawings), "adjacencies": EXPECTED_ADJACENCIES}
    return plan


def reconcile_variant(api: Gns3, variant: VariantSpec, timeout: float) -> dict:
    variant.project_dir.mkdir(parents=True, exist_ok=True)
    project_id = resolve_project(api, variant, allow_create=True)
    project = open_project(api, project_id)
    if not project.get("show_interface_labels"):
        api.call("PUT", f"/v2/projects/{project_id}", {"show_interface_labels": True})
    node_plan = plan_nodes(api.nodes(project_id))
    apply_node_plan(api, project_id, node_plan)
    nodes = api.nodes(project_id)
    link_plan = plan_links(api.links(project_id), nodes)
    apply_link_plan(api, project_id, link_plan, nodes)
    drawing_plan = plan_drawings(api.drawings(project_id), variant)
    apply_drawing_plan(api, project_id, drawing_plan)
    started = start_nodes(api, project_id, api.nodes(project_id))
    summary = {"project_id": project_id, "nodes": node_plan, "started": started, "links": link_plan, "drawings": drawing_plan}
    with Consoles(api.nodes(project_id)) as lab:
        pending = wait_for_consoles(lab, NODE_NAMES, time.monotonic() + timeout)
        if pending:
            return {**summary, "ok": False, "consoles_not_ready": pending}
        for router in ROUTERS:
            configure_router(lab, router, variant)
        for router in ROUTERS:
            configure_pc(lab, router)
        summary["configured"] = [*(router.name for router in ROUTERS), *(router.pc_name for router in ROUTERS)]
        convergence = converge(api, project_id, variant, lab, timeout)
    return {**summary, **convergence, "ok": convergence["adjacencies"]["ready"] and not node_plan["unexpected"]}


def command_reconcile(args: argparse.Namespace) -> int:
    api = connect(read_only=args.dry_run)
    variants = selected_variants(args.project)
    if args.dry_run:
        summary = per_variant(variants, lambda variant: plan_variant(api, variant))
    else:
        summary = per_variant(variants, lambda variant: reconcile_variant(api, variant, args.convergence_timeout))
    return emit({"mode": "dry-run" if args.dry_run else "apply", "server": api.url, "authenticated": bool(api.authorization), **summary})


def launch_variant(api: Gns3, variant: VariantSpec, timeout: float) -> dict:
    project_id = resolve_project(api, variant)
    open_project(api, project_id)
    nodes = api.nodes(project_id)
    missing = sorted(set(NODE_NAMES) - {node["name"] for node in nodes})
    if missing:
        return {"ok": False, "missing_nodes": missing, "next_step": f"run reconcile --project {variant.key}"}
    started = start_nodes(api, project_id, nodes)
    with Consoles(api.nodes(project_id)) as lab:
        pending = wait_for_consoles(lab, NODE_NAMES, time.monotonic() + timeout)
        convergence = converge(api, project_id, variant, lab, timeout)
    ok = not pending and convergence["adjacencies"]["ready"]
    return {"ok": ok, "project_id": project_id, "started": started, "consoles_not_ready": pending, **convergence}


def command_launch(args: argparse.Namespace) -> int:
    api = connect(read_only=False)
    return emit(per_variant(selected_variants(args.project), lambda variant: launch_variant(api, variant, args.timeout)))


def doctor_variant(api: Gns3, variant: VariantSpec) -> dict:
    ev = run_doctor(api, variant)
    return {"ok": ev.ok, "checks": ev.checks}


def command_doctor(args: argparse.Namespace) -> int:
    api = connect(read_only=True)
    return emit(per_variant(selected_variants(args.project), lambda variant: doctor_variant(api, variant)))


def verify_variant(api: Gns3, variant: VariantSpec, names: list[str]) -> VariantRun:
    doctor = run_doctor(api, variant)
    features = {}
    for name in names:
        ev = features[name] = Evidence(name)
        if not doctor.ok:
            ev.check("doctor healthy before driving", False, "see the topology and health check section")
            continue
        try:
            project_id = resolve_project(api, variant)
            with Consoles(api.nodes(project_id)) as lab:
                FEATURES[name].drive(api, project_id, variant, lab, ev)
        except (*CONSOLE_FAILURES, Gns3Error) as error:
            ev.check("feature ran to completion", False, f"{type(error).__name__}: {error}")
    return VariantRun(variant, doctor, features)


def command_verify(args: argparse.Namespace) -> int:
    api = connect(read_only=False)
    names = list(FEATURES) if args.feature == "all" else [args.feature]
    runs = [verify_variant(api, variant, names) for variant in selected_variants(args.project)]
    write_report(args.report_file, render_report(runs))
    projects = {
        run.variant.project_name: {
            "ok": run.ok,
            "doctor_ok": run.doctor.ok,
            "features": {
                name: {"ok": ev.ok, "passed": ev.passed, "failed": [check["check"] for check in ev.checks if not check["ok"]]}
                for name, ev in run.features.items()
            },
        }
        for run in runs
    }
    return emit({"ok": all(run.ok for run in runs), "report_file": args.report_file.as_posix(), "projects": projects})


def cleanup_variant(api: Gns3, variant: VariantSpec, stop: bool) -> dict:
    project_id = resolve_project(api, variant)
    nodes = api.nodes(project_id)
    plan = plan_links(api.links(project_id), nodes)
    apply_link_plan(api, project_id, {"delete": [], "create": [], "repair": plan["repair"]}, nodes)
    restored, skipped = [], []
    with Consoles(nodes) as lab:
        for router in ROUTERS:
            try:
                lab.run(router.name, "configure terminal")
                for spec in router_interfaces(router, variant):
                    if spec.role.no_shutdown:
                        lab.run(router.name, f"interface {spec.name}")
                        lab.run(router.name, "no shutdown")
                        lab.run(router.name, "exit")
                lab.run(router.name, "end")
                restored.append(router.name)
            except CONSOLE_FAILURES as error:
                skipped.append(f"{router.name}: {error}")
    stopped = stop_nodes(api, project_id, nodes) if stop else []
    return {
        "ok": True,
        "links_repaired": [entry["endpoints"] for entry in plan["repair"]],
        "interfaces_restored_on": restored,
        "skipped": skipped,
        "stopped": stopped,
    }


def command_cleanup(args: argparse.Namespace) -> int:
    api = connect(read_only=False)
    summary = per_variant(selected_variants(args.project), lambda variant: cleanup_variant(api, variant, args.stop_nodes))
    return emit({**summary, "report_file": DEFAULT_REPORT_FILE.as_posix()})


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="verify_network_fac.py",
        description="Reconcile, launch, check, and verify the network_fac Multi-Area and network_fac_single Single-Area OSPFv2 labs in GNS3.",
    )
    target = argparse.ArgumentParser(add_help=False)
    target.add_argument(
        "--project",
        choices=(*VARIANTS, "both"),
        default="both",
        help="multi drives network_fac, single drives network_fac_single, and both drives multi and then single",
    )
    commands = parser.add_subparsers(dest="command", required=True)
    reconcile = commands.add_parser("reconcile", parents=[target], help="converge nodes, links, drawings, and router and VPCS config to specs.md")
    reconcile.add_argument("--dry-run", action="store_true", help="print the plan using GET requests only")
    reconcile.add_argument("--convergence-timeout", type=float, default=90, help="seconds to wait for consoles and for each convergence phase")
    reconcile.set_defaults(handler=command_reconcile)
    launch = commands.add_parser("launch", parents=[target], help="open the project, start stopped nodes, and wait for OSPF convergence")
    launch.add_argument("--timeout", type=float, default=90, help="seconds to wait for consoles and for each convergence phase")
    launch.set_defaults(handler=command_launch)
    doctor = commands.add_parser("doctor", parents=[target], help="read-only health check of the GNS3 server, topology, and OSPF state")
    doctor.set_defaults(handler=command_doctor)
    verify = commands.add_parser("verify", parents=[target], help="drive one feature or all features and write the Markdown report")
    verify.add_argument("--feature", required=True, choices=[*FEATURES, "all"])
    verify.add_argument("--report-file", type=pathlib.Path, default=DEFAULT_REPORT_FILE, help="Markdown report path, replaced atomically on each run")
    verify.set_defaults(handler=command_verify)
    cleanup = commands.add_parser("cleanup", parents=[target], help="clear link faults and bring spec interfaces back up, keeping the report")
    cleanup.add_argument("--stop-nodes", action="store_true", help="also stop the 18 project nodes one at a time")
    cleanup.set_defaults(handler=command_cleanup)
    return parser


def main() -> int:
    args = build_parser().parse_args()
    try:
        return args.handler(args)
    except (Gns3Error, ConsoleError) as error:
        print(json.dumps({"ok": False, "error": f"{type(error).__name__}: {error}"}), file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
