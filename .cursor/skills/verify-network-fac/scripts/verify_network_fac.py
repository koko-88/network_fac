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
from dataclasses import dataclass, field

PROJECT_ID = "c3207814-8c82-45bd-a0e9-b0f87678e8c0"
PROJECT_NAME = "network_fac"
PROJECT_PATH = f"/v2/projects/{PROJECT_ID}"
COMPUTE_ID = "vm"
FRR_TEMPLATE_ID = "3b7f41b3-6b51-4116-9884-7fc5a22b8114"
VPCS_TEMPLATE_ID = "19021f99-e36f-394d-b4a1-8aaa902ab9cc"
REPO_ROOT = pathlib.Path(__file__).resolve().parents[4]
DEFAULT_ARTIFACTS_DIR = REPO_ROOT / "artifacts" / "verify-network-fac"
MIN_NODE_DISTANCE = 80
OSPF_DISTANCE = 110
FULL_STATE = "Full/-"
PING_COUNT = 3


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
    home_area: int
    router_id: str
    loopback: str
    lan_subnet: str
    lan_address: str
    gateway: str
    pc_ip: str
    position: tuple[int, int]
    pc_position: tuple[int, int]


def router_spec(index: int, home_area: int, position: tuple[int, int], pc_position: tuple[int, int]) -> RouterSpec:
    router_id = ".".join([str(index)] * 4)
    lan = f"192.168.{index}"
    return RouterSpec(
        name=f"R{index}",
        pc_name=f"PC{index}",
        home_area=home_area,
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
    router_spec(1, 0, (0, -220), (0, -370)),
    router_spec(2, 0, (-160, 40), (-160, 200)),
    router_spec(3, 0, (160, 40), (160, 200)),
    router_spec(4, 1, (-420, 40), (-420, 200)),
    router_spec(5, 1, (-680, -160), (-860, -160)),
    router_spec(6, 1, (-680, 220), (-860, 220)),
    router_spec(7, 2, (420, 40), (420, 200)),
    router_spec(8, 2, (680, -160), (860, -160)),
    router_spec(9, 2, (680, 220), (860, 220)),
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
    area: int
    subnet: str


def wan_link(low: int, low_eth: int, high: int, high_eth: int, area: int) -> WanLinkSpec:
    net = f"10.0.{low}{high}"
    return WanLinkSpec(
        WanEnd(f"R{low}", low_eth, f"{net}.1/30"),
        WanEnd(f"R{high}", high_eth, f"{net}.2/30"),
        area,
        f"{net}.0/30",
    )


WAN_LINKS = (
    wan_link(1, 1, 2, 1, 0),
    wan_link(1, 2, 3, 1, 0),
    wan_link(2, 2, 3, 2, 0),
    wan_link(2, 3, 4, 3, 1),
    wan_link(4, 1, 5, 1, 1),
    wan_link(4, 2, 6, 1, 1),
    wan_link(5, 2, 6, 2, 1),
    wan_link(3, 3, 7, 3, 2),
    wan_link(7, 1, 8, 1, 2),
    wan_link(7, 2, 9, 1, 2),
    wan_link(8, 2, 9, 2, 2),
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


def router_interfaces(router: RouterSpec) -> tuple[InterfaceSpec, ...]:
    return (
        InterfaceSpec("lo", router.loopback, router.loopback, router.home_area, LOOPBACK_ROLE),
        InterfaceSpec("eth0", router.lan_address, router.lan_subnet, router.home_area, LAN_ROLE),
        *(
            InterfaceSpec(f"eth{local.eth}", local.address, link.subnet, link.area, WAN_ROLE)
            for local, _, link in wan_ports(router.name)
        ),
    )


def expected_neighbor_ids(router_name: str) -> set[str]:
    return {ROUTER_BY_NAME[peer.router].router_id for _, peer, _ in wan_ports(router_name)}


EXPECTED_ADJACENCIES = sum(len(wan_ports(router.name)) for router in ROUTERS)


def area_id(value: object) -> str:
    text = str(value)
    return f"0.0.0.{text}" if text.isdigit() else text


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


CANVAS_ZONES = (
    CanvasZoneSpec("Area 1", -920, -240, -330, 320, "#dae8fc", "#6c8ebf"),
    CanvasZoneSpec("Area 0 (Backbone)", -250, -430, 310, 300, "#fff2cc", "#d6b656"),
    CanvasZoneSpec("Area 2", 330, -240, 960, 320, "#d5e8d4", "#82b366"),
)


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


DRAWINGS = tuple(drawing for zone in CANVAS_ZONES for drawing in zone_drawings(zone))

SHOW_COMMANDS = (
    "show ip ospf neighbor",
    "show ip route ospf",
    "show ip ospf interface",
    "show ip ospf",
    "show ip ospf database",
)
SHOWCASE_ORDER = ("R2", "R3", "R1", "R4", "R5", "R6", "R7", "R8", "R9")
PING_PLAN = tuple(
    (source.pc_name, target.pc_ip)
    for index, source in enumerate(ROUTERS)
    for target in ROUTERS[index + 1 :]
)
PERSISTENCE_PINGS = (
    ("PC1", ROUTER_BY_NAME["R9"].pc_ip),
    ("PC4", ROUTER_BY_NAME["R9"].pc_ip),
    ("PC9", ROUTER_BY_NAME["R4"].pc_ip),
)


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

    def project(self) -> dict:
        return self.call("GET", PROJECT_PATH)

    def nodes(self) -> list[dict]:
        return self.call("GET", f"{PROJECT_PATH}/nodes")

    def links(self) -> list[dict]:
        return self.call("GET", f"{PROJECT_PATH}/links")

    def drawings(self) -> list[dict]:
        return self.call("GET", f"{PROJECT_PATH}/drawings")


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
        deadline = time.monotonic() + timeout
        raw = ""
        while True:
            text = clean(raw)
            if self.dialect.prompt.search(text):
                return text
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

    def drop(self, name: str) -> None:
        session = self.sessions.pop(name, None)
        if session:
            session.close()

    def close(self) -> None:
        for name in list(self.sessions):
            self.drop(name)


def extract_json(output: str) -> dict:
    start, end = output.find("{"), output.rfind("}")
    if start < 0 or end < start:
        raise ConsoleError(f"no JSON object in {output[:160]!r}")
    try:
        return json.loads(output[start : end + 1])
    except json.JSONDecodeError as error:
        raise ConsoleError(f"invalid JSON: {error}") from error


def now() -> str:
    return datetime.datetime.now().astimezone().isoformat(timespec="seconds")


@dataclass
class Evidence:
    feature: str
    started_at: str = field(default_factory=now)
    transcript: list[str] = field(default_factory=list)
    checks: list[dict] = field(default_factory=list)

    def check(self, name: str, ok: object, detail: object = None) -> bool:
        self.checks.append({"check": name, "ok": bool(ok), "detail": detail})
        return bool(ok)

    @property
    def ok(self) -> bool:
        return bool(self.checks) and all(check["ok"] for check in self.checks)

    def report(self) -> dict:
        return {
            "feature": self.feature,
            "ok": self.ok,
            "started_at": self.started_at,
            "finished_at": now(),
            "checks": self.checks,
        }


def show(lab: Consoles, ev: Evidence, name: str, command: str, timeout: float = 20) -> str:
    output = lab.run(name, command, timeout)
    ev.transcript.append(f"===== {name} | {command} | {now()} =====\n{output.strip()}\n")
    return output


def show_json(lab: Consoles, ev: Evidence, name: str, command: str) -> dict:
    return extract_json(show(lab, ev, name, command))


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


def interface_problems(router: RouterSpec, data: dict) -> list[str]:
    actual = data.get("interfaces", {})
    problems = []
    for spec in router_interfaces(router):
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


def process_problems(router: RouterSpec, data: dict) -> list[str]:
    areas = {area_id(spec.area) for spec in router_interfaces(router)}
    problems = []
    if data.get("routerId") != router.router_id:
        problems.append(f"routerId {data.get('routerId')}")
    if data.get("attachedAreaCounter") != len(areas):
        problems.append(f"attachedAreaCounter {data.get('attachedAreaCounter')}")
    if {area_id(area) for area in data.get("areas", {})} != areas:
        problems.append(f"areas {sorted(data.get('areas', {}))}")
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


def router_blocks(router: RouterSpec) -> dict[str, tuple[str, ...]]:
    interfaces = router_interfaces(router)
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


def stray_lines(router: RouterSpec, running: dict[str, set[str]]) -> dict[str, list[str]]:
    stray = {}
    for header, lines in router_blocks(router).items():
        extra = sorted(line for line in running.get(header, ()) if line.startswith(MANAGED_PREFIXES) and line not in lines)
        if extra:
            stray[header] = extra
    return stray


def router_commands(router: RouterSpec, stray: dict[str, list[str]]) -> list[str]:
    blocks = router_blocks(router)
    commands = ["configure terminal", f"hostname {router.name}"]
    for spec in router_interfaces(router):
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


def running_config_problems(router: RouterSpec, text: str) -> list[str]:
    running = parse_running_config(text)
    problems = [] if f"hostname {router.name}" in running[""] else [f"hostname {router.name} missing"]
    for header, lines in router_blocks(router).items():
        problems += [f"{header}: {line} missing" for line in lines if line not in running.get(header, set())]
    return problems


def pc_commands(router: RouterSpec) -> list[str]:
    return [f"ip {router.pc_ip}/24 {router.gateway}", "save"]


def pc_config_ok(router: RouterSpec, output: str) -> bool:
    address = re.search(rf"IP/MASK\s*:\s*{re.escape(router.pc_ip)}/24\b", output)
    gateway = re.search(rf"GATEWAY\s*:\s*{re.escape(router.gateway)}\b", output)
    return bool(address and gateway)


def ping_replies(output: str, target: str) -> int:
    return len(re.findall(rf"\bbytes from {re.escape(target)}\s+icmp_seq=", output))


def link_key(link: dict, names: dict[str, str]) -> frozenset[Endpoint]:
    return frozenset(
        (names.get(end["node_id"], end["node_id"]), end["adapter_number"], end["port_number"]) for end in link["nodes"]
    )


def plan_project(project: dict) -> dict:
    return {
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


def plan_drawings(drawings: list[dict]) -> dict:
    wanted = [drawing_key(drawing) for drawing in DRAWINGS]
    delete = []
    for drawing in drawings:
        key = drawing_key(drawing)
        if key in wanted:
            wanted.remove(key)
        else:
            delete.append(drawing["drawing_id"])
    create = [drawing for drawing in DRAWINGS if drawing_key(drawing) in wanted]
    return {"delete": delete, "create": create, "kept": len(DRAWINGS) - len(create)}


def ensure_project_open(api: Gns3) -> dict:
    project = api.project()
    if project["status"] != "opened":
        api.call("POST", f"{PROJECT_PATH}/open", {}, timeout=300)
    return api.project()


def create_node(api: Gns3, spec: NodeSpec) -> dict:
    payload = {"name": spec.name, "x": spec.x, "y": spec.y}
    if spec.template.needs_compute_id:
        payload["compute_id"] = COMPUTE_ID
    node = api.call("POST", f"{PROJECT_PATH}/templates/{spec.template.template_id}", payload, timeout=300)
    if (node["name"], node["x"], node["y"]) != (spec.name, spec.x, spec.y):
        node = api.call("PUT", f"{PROJECT_PATH}/nodes/{node['node_id']}", {"name": spec.name, "x": spec.x, "y": spec.y})
    return node


def apply_node_plan(api: Gns3, plan: dict) -> None:
    specs = {spec.name: spec for spec in NODES}
    for rename in plan["rename"]:
        spec = specs[rename["to"]]
        api.call("PUT", f"{PROJECT_PATH}/nodes/{rename['node_id']}", {"name": spec.name, "x": spec.x, "y": spec.y})
    for move in plan["move"]:
        x, y = move["to"]
        api.call("PUT", f"{PROJECT_PATH}/nodes/{move['node_id']}", {"x": x, "y": y})
    for name in plan["create"]:
        create_node(api, specs[name])


def apply_link_plan(api: Gns3, plan: dict, nodes: list[dict]) -> None:
    ids = {node["name"]: node["node_id"] for node in nodes}
    for entry in plan["delete"]:
        api.call("DELETE", f"{PROJECT_PATH}/links/{entry['link_id']}")
    for entry in plan["repair"]:
        api.call("PUT", f"{PROJECT_PATH}/links/{entry['link_id']}", {"suspend": False, "filters": {}})
    for endpoints in plan["create"]:
        body = [{"node_id": ids[name], "adapter_number": adapter, "port_number": port} for name, adapter, port in endpoints]
        api.call("POST", f"{PROJECT_PATH}/links", {"nodes": body})


def apply_drawing_plan(api: Gns3, plan: dict) -> None:
    for drawing_id in plan["delete"]:
        api.call("DELETE", f"{PROJECT_PATH}/drawings/{drawing_id}")
    for drawing in plan["create"]:
        api.call("POST", f"{PROJECT_PATH}/drawings", drawing)


def start_nodes(api: Gns3, nodes: list[dict]) -> list[str]:
    by_name = {node["name"]: node for node in nodes}
    started = []
    for name in NODE_NAMES:
        node = by_name.get(name)
        if node and node["status"] != "started":
            api.call("POST", f"{PROJECT_PATH}/nodes/{node['node_id']}/start", {}, timeout=300)
            started.append(name)
    return started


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
            data = extract_json(lab.run(router.name, "show ip ospf neighbor json"))
            routes = extract_json(lab.run(router.name, "show ip route ospf json"))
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
        ready = report["full"] == EXPECTED_ADJACENCIES and report["routers_with_all_lans"] == len(ROUTERS)
        if ready or time.monotonic() >= deadline:
            return report
        time.sleep(3)


def configure_router(lab: Consoles, router: RouterSpec) -> None:
    stray = stray_lines(router, parse_running_config(lab.run(router.name, "show running-config")))
    errors = []
    for command in router_commands(router, stray):
        output = lab.run(router.name, command, timeout=30)
        errors += [f"{command}: {line}" for line in output.splitlines() if line.startswith("%")]
    if errors:
        raise ConsoleError(f"{router.name} rejected {errors}")


def configure_pc(lab: Consoles, router: RouterSpec) -> None:
    for command in pc_commands(router):
        lab.run(router.pc_name, command, timeout=30)


def run_doctor(api: Gns3) -> Evidence:
    ev = Evidence("doctor")
    try:
        version = api.call("GET", "/v2/version")
    except Gns3Error as error:
        ev.check("GNS3 server reachable", False, str(error))
        return ev
    ev.check("GNS3 server reachable", True, {"url": api.url, "version": version.get("version")})
    compute = next((c for c in api.call("GET", "/v2/computes") if c["compute_id"] == COMPUTE_ID), None)
    ev.check("compute vm connected", compute and compute.get("connected"), compute and compute.get("host"))
    project = api.project()
    opened = project["name"] == PROJECT_NAME and project["status"] == "opened"
    if not ev.check("network_fac opened", opened, {"name": project["name"], "status": project["status"]}):
        return ev
    nodes, links = api.nodes(), api.links()
    by_name = {node["name"]: node for node in nodes}
    types = {spec.name: spec.template.node_type for spec in NODES}
    missing = sorted(set(NODE_NAMES) - set(by_name))
    extra = sorted(set(by_name) - set(NODE_NAMES))
    wrong = sorted(
        name for name in NODE_NAMES
        if name in by_name and (by_name[name]["compute_id"] != COMPUTE_ID or by_name[name]["node_type"] != types[name])
    )
    ev.check("exactly the 18 expected nodes exist on compute vm", not (missing or extra or wrong), {"missing": missing, "extra": extra, "wrong_compute_or_type": wrong})
    stopped = sorted(name for name in NODE_NAMES if by_name.get(name, {}).get("status") != "started")
    ev.check("all 18 nodes started", not stopped, {"not_started": stopped})
    plan = plan_links(links, nodes)
    ev.check("exactly the 20 expected links exist", not plan["delete"] and not plan["create"], {"missing": plan["create"], "unexpected": plan["delete"]})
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
                router_ids[router.name] = extract_json(lab.run(router.name, "show ip ospf json")).get("routerId")
            except CONSOLE_FAILURES as error:
                router_ids[router.name] = f"error: {error}"
        wrong_ids = {name: value for name, value in router_ids.items() if value != ROUTER_BY_NAME[name].router_id}
        ev.check("all 9 routers report the expected router ID", not wrong_ids, wrong_ids or router_ids)
        report = adjacency_report(lab)
        ev.check(
            f"{EXPECTED_ADJACENCIES} OSPF neighbor entries are {FULL_STATE} and all 9 routers installed 9 LAN routes",
            report["full"] == EXPECTED_ADJACENCIES and report["routers_with_all_lans"] == len(ROUTERS),
            report,
        )
    return ev


def ping_check(lab: Consoles, ev: Evidence, source: str, target: str, label: str = "") -> bool:
    output = show(lab, ev, source, f"ping {target} -c {PING_COUNT}", timeout=40)
    received = ping_replies(output, target)
    loss = round(100 * (PING_COUNT - received) / PING_COUNT)
    return ev.check(f"{label}{source} ping {target} has 0% loss", received == PING_COUNT, {"received": received, "sent": PING_COUNT, "loss_percent": loss})


def set_interface(lab: Consoles, ev: Evidence, router: str, eth: int, up: bool) -> None:
    for command in ("configure terminal", f"interface eth{eth}", "no shutdown" if up else "shutdown", "end"):
        show(lab, ev, router, command)


def verify_ospf_multi_area(api: Gns3, lab: Consoles, ev: Evidence) -> None:
    total = 0
    for name in SHOWCASE_ORDER:
        router = ROUTER_BY_NAME[name]
        outputs = {command: show(lab, ev, name, command) for command in SHOW_COMMANDS}
        database = outputs["show ip ospf database"]
        ev.check(f"{name} LSDB lists Router Link States", "Router Link States" in database)
        ev.check(f"{name} LSDB lists Summary Link States", "Summary Link States" in database)
        show(lab, ev, name, "show ip ospf database json")
        count, problems = neighbor_problems(router, show_json(lab, ev, name, "show ip ospf neighbor json"))
        total += count
        ev.check(f"{name} has {len(expected_neighbor_ids(name))} {FULL_STATE} neighbors", not problems, problems)
        problems = route_problems(router, show_json(lab, ev, name, "show ip route ospf json"))
        ev.check(f"{name} has all 9 LAN routes with distance {OSPF_DISTANCE}", not problems, problems)
        problems = interface_problems(router, show_json(lab, ev, name, "show ip ospf interface json"))
        ev.check(f"{name} OSPF interfaces match role, area, and cost", not problems, problems)
        problems = process_problems(router, show_json(lab, ev, name, "show ip ospf json"))
        ev.check(f"{name} router ID and attached area count", not problems, problems)
    ev.check(f"{EXPECTED_ADJACENCIES} {FULL_STATE} adjacencies in total", total == EXPECTED_ADJACENCIES, total)


def verify_lan_reachability(api: Gns3, lab: Consoles, ev: Evidence) -> None:
    for router in ROUTERS:
        output = show(lab, ev, router.pc_name, "show ip")
        ev.check(f"{router.pc_name} uses {router.pc_ip}/24 with gateway {router.gateway}", pc_config_ok(router, output))
    for source, target in PING_PLAN:
        ping_check(lab, ev, source, target)


def verify_link_failover(api: Gns3, lab: Consoles, ev: Evidence) -> None:
    near, far, pc = PRIMARY_LINK.a, PRIMARY_LINK.b, FAILOVER_ROUTER.pc_name
    target = FAILOVER_PEER.pc_ip

    def route_probe(expected: RouteExpectation):
        def probe() -> tuple[bool, object]:
            data = extract_json(lab.run(near.router, "show ip route ospf json"))
            return route_matches(data, expected), selected_route(data, expected.prefix)
        return probe

    def recovery_probe() -> tuple[bool, object]:
        neighbors = extract_json(lab.run(near.router, "show ip ospf neighbor json")).get("neighbors", {})
        routes = extract_json(lab.run(near.router, "show ip route ospf json"))
        states = [entry.get("nbrState") for entry in neighbors.get(FAILOVER_PEER.router_id, [])]
        ok = FULL_STATE in states and route_matches(routes, DIRECT_ROUTE)
        return ok, {"neighbor": states, "route": selected_route(routes, DIRECT_ROUTE.prefix)}

    before = show_json(lab, ev, near.router, "show ip route ospf json")
    ok = ev.check(
        f"before fault {near.router} reaches {DIRECT_ROUTE.prefix} at [110/20] via {DIRECT_ROUTE.nexthop} {DIRECT_ROUTE.interface}",
        route_matches(before, DIRECT_ROUTE),
        selected_route(before, DIRECT_ROUTE.prefix),
    )
    ok = ping_check(lab, ev, pc, target, "before fault ") and ok
    if not ok:
        return
    try:
        for end in (near, far):
            set_interface(lab, ev, end.router, end.eth, up=False)
        converged, route, seconds = poll(route_probe(BACKUP_ROUTE), FAILOVER_TIMEOUT)
        ev.check(
            f"after fault {near.router} reaches {BACKUP_ROUTE.prefix} at [110/30] via {BACKUP_ROUTE.nexthop} {BACKUP_ROUTE.interface}",
            converged,
            {"seconds": seconds, "route": route},
        )
        for command in ("show ip ospf neighbor", "show ip route ospf", "show ip ospf database"):
            show(lab, ev, near.router, command)
        ping_check(lab, ev, pc, target, "during fault ")
    finally:
        for end in (near, far):
            set_interface(lab, ev, end.router, end.eth, up=True)
        recovered, state, seconds = poll(recovery_probe, RECOVERY_TIMEOUT)
        ev.check(
            f"after recovery {FAILOVER_PEER.router_id} is {FULL_STATE} and {DIRECT_ROUTE.prefix} is back at [110/20] via {DIRECT_ROUTE.nexthop}",
            recovered,
            {"seconds": seconds, "state": state},
        )
        for command in ("show ip ospf neighbor", "show ip route ospf"):
            show(lab, ev, near.router, command)
        ping_check(lab, ev, pc, target, "after recovery ")


def verify_persistence(api: Gns3, lab: Consoles, ev: Evidence) -> None:
    lab.close()
    api.call("POST", f"{PROJECT_PATH}/nodes/stop", {}, timeout=600)
    statuses = {node["name"]: node["status"] for node in api.nodes()}
    ev.check("all 18 nodes stopped", all(statuses.get(name) == "stopped" for name in NODE_NAMES), statuses)
    started = start_nodes(api, api.nodes())
    statuses = {node["name"]: node["status"] for node in api.nodes()}
    ev.check("all 18 nodes started again without config commands", all(statuses.get(name) == "started" for name in NODE_NAMES), {"started": started})
    deadline = time.monotonic() + PERSISTENCE_TIMEOUT
    pending = wait_for_consoles(lab, NODE_NAMES, deadline)
    ev.check("all 18 consoles answer after restart", not pending, pending)
    report = wait_for_adjacencies(lab, deadline)
    ev.check(
        f"{EXPECTED_ADJACENCIES} {FULL_STATE} adjacencies and all LAN routes installed after restart",
        report["full"] == EXPECTED_ADJACENCIES and report["routers_with_all_lans"] == len(ROUTERS),
        report,
    )
    for router in ROUTERS:
        problems = running_config_problems(router, show(lab, ev, router.name, "show running-config"))
        ev.check(f"{router.name} running-config survived restart", not problems, problems)
    for router in ROUTERS:
        output = show(lab, ev, router.pc_name, "show ip")
        ev.check(f"{router.pc_name} kept {router.pc_ip}/24 with gateway {router.gateway}", pc_config_ok(router, output))
    for source, target in PERSISTENCE_PINGS:
        ping_check(lab, ev, source, target, "after restart ")


FEATURES = {
    "ospf-multi-area": verify_ospf_multi_area,
    "lan-reachability": verify_lan_reachability,
    "link-failover": verify_link_failover,
    "persistence": verify_persistence,
}


def emit(payload: dict) -> None:
    print(json.dumps(payload, indent=2, default=str))


def command_reconcile(args: argparse.Namespace) -> int:
    api = connect(read_only=args.dry_run)
    if args.dry_run:
        project = api.project()
        plan = {"mode": "dry-run", "server": api.url, "authenticated": bool(api.authorization), "project": plan_project(project)}
        if project["status"] == "opened":
            nodes = api.nodes()
            statuses = {node["name"]: node["status"] for node in nodes}
            plan["nodes"] = plan_nodes(nodes)
            plan["start"] = [name for name in NODE_NAMES if statuses.get(name) != "started"]
            plan["links"] = plan_links(api.links(), nodes)
            plan["drawings"] = plan_drawings(api.drawings())
        else:
            plan["note"] = "project is closed, so node, link, and drawing plans are computed after it opens"
        plan["router_configs"] = {router.name: router_commands(router, {}) for router in ROUTERS}
        plan["vpcs_configs"] = {router.pc_name: pc_commands(router) for router in ROUTERS}
        plan["expected"] = {"nodes": len(NODES), "links": len(LINKS), "drawings": len(DRAWINGS), "adjacencies": EXPECTED_ADJACENCIES}
        emit(plan)
        return 0
    project = ensure_project_open(api)
    if not project.get("show_interface_labels"):
        api.call("PUT", PROJECT_PATH, {"show_interface_labels": True})
    node_plan = plan_nodes(api.nodes())
    apply_node_plan(api, node_plan)
    nodes = api.nodes()
    link_plan = plan_links(api.links(), nodes)
    apply_link_plan(api, link_plan, nodes)
    drawing_plan = plan_drawings(api.drawings())
    apply_drawing_plan(api, drawing_plan)
    started = start_nodes(api, api.nodes())
    summary = {"mode": "apply", "nodes": node_plan, "started": started, "links": link_plan, "drawings": drawing_plan}
    with Consoles(api.nodes()) as lab:
        pending = wait_for_consoles(lab, NODE_NAMES, time.monotonic() + args.convergence_timeout)
        if pending:
            emit({**summary, "ok": False, "consoles_not_ready": pending})
            return 1
        for router in ROUTERS:
            configure_router(lab, router)
        for router in ROUTERS:
            configure_pc(lab, router)
        summary["configured"] = [*(router.name for router in ROUTERS), *(router.pc_name for router in ROUTERS)]
        report = wait_for_adjacencies(lab, time.monotonic() + args.convergence_timeout)
    ok = (
        report["full"] == EXPECTED_ADJACENCIES
        and report["routers_with_all_lans"] == len(ROUTERS)
        and not node_plan["unexpected"]
    )
    emit({**summary, "adjacencies": report, "ok": ok})
    return 0 if ok else 1


def command_launch(args: argparse.Namespace) -> int:
    api = connect(read_only=False)
    ensure_project_open(api)
    missing = sorted(set(NODE_NAMES) - {node["name"] for node in api.nodes()})
    if missing:
        emit({"ok": False, "missing_nodes": missing, "next_step": "run reconcile"})
        return 1
    started = start_nodes(api, api.nodes())
    deadline = time.monotonic() + args.timeout
    with Consoles(api.nodes()) as lab:
        pending = wait_for_consoles(lab, NODE_NAMES, deadline)
        report = wait_for_adjacencies(lab, deadline)
    ok = not pending and report["full"] == EXPECTED_ADJACENCIES and report["routers_with_all_lans"] == len(ROUTERS)
    emit({"ok": ok, "started": started, "consoles_not_ready": pending, "adjacencies": report})
    return 0 if ok else 1


def command_doctor(args: argparse.Namespace) -> int:
    api = connect(read_only=True)
    ev = run_doctor(api)
    emit({"healthy": ev.ok, "checks": ev.checks})
    return 0 if ev.ok else 1


def command_verify(args: argparse.Namespace) -> int:
    api = connect(read_only=False)
    run_id = args.run_id or datetime.datetime.now().strftime("%Y%m%dT%H%M%S")
    run_dir = args.artifacts_dir / run_id
    run_dir.mkdir(parents=True, exist_ok=True)
    health = run_doctor(api)
    (run_dir / "doctor.json").write_text(json.dumps({"healthy": health.ok, "checks": health.checks}, indent=2, default=str), encoding="utf-8")
    names = list(FEATURES) if args.feature == "all" else [args.feature]
    results = {}
    for name in names:
        ev = Evidence(name)
        if health.ok:
            with Consoles(api.nodes()) as lab:
                try:
                    FEATURES[name](api, lab, ev)
                except (*CONSOLE_FAILURES, Gns3Error) as error:
                    ev.check("feature ran to completion", False, f"{type(error).__name__}: {error}")
        else:
            ev.check("doctor healthy before driving", False, "see doctor.json")
        (run_dir / f"{name}.txt").write_text("\n".join(ev.transcript), encoding="utf-8")
        (run_dir / f"{name}.json").write_text(json.dumps(ev.report(), indent=2, default=str), encoding="utf-8")
        failed = [check["check"] for check in ev.checks if not check["ok"]]
        results[name] = {"ok": ev.ok, "passed": len(ev.checks) - len(failed), "failed": failed}
    summary = {
        "run_id": run_id,
        "artifacts": run_dir.as_posix(),
        "doctor_healthy": health.ok,
        "features": results,
        "ok": health.ok and all(result["ok"] for result in results.values()),
    }
    (run_dir / "summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    emit(summary)
    return 0 if summary["ok"] else 1


def command_cleanup(args: argparse.Namespace) -> int:
    api = connect(read_only=False)
    nodes = api.nodes()
    plan = plan_links(api.links(), nodes)
    apply_link_plan(api, {"delete": [], "create": [], "repair": plan["repair"]}, nodes)
    restored, errors = [], []
    with Consoles(nodes) as lab:
        for router in ROUTERS:
            try:
                lab.run(router.name, "configure terminal")
                for spec in router_interfaces(router):
                    if spec.role.no_shutdown:
                        lab.run(router.name, f"interface {spec.name}")
                        lab.run(router.name, "no shutdown")
                        lab.run(router.name, "exit")
                lab.run(router.name, "end")
                restored.append(router.name)
            except CONSOLE_FAILURES as error:
                errors.append(f"{router.name}: {error}")
    stopped = []
    if args.stop_nodes:
        for node in nodes:
            if node["name"] in NODE_NAMES and node["status"] != "stopped":
                api.call("POST", f"{PROJECT_PATH}/nodes/{node['node_id']}/stop", {}, timeout=300)
                stopped.append(node["name"])
    emit({
        "links_repaired": [entry["endpoints"] for entry in plan["repair"]],
        "interfaces_restored_on": restored,
        "skipped": errors,
        "stopped": stopped,
        "artifacts_kept": DEFAULT_ARTIFACTS_DIR.as_posix(),
    })
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="verify_network_fac.py",
        description="Reconcile, launch, check, and verify the network_fac Multi-Area OSPFv2 lab in GNS3.",
    )
    commands = parser.add_subparsers(dest="command", required=True)
    reconcile = commands.add_parser("reconcile", help="converge nodes, links, drawings, and router and VPCS config to specs.md")
    reconcile.add_argument("--dry-run", action="store_true", help="print the plan using GET requests only")
    reconcile.add_argument("--convergence-timeout", type=float, default=90, help="seconds to wait for consoles and for each convergence phase")
    reconcile.set_defaults(handler=command_reconcile)
    launch = commands.add_parser("launch", help="open the project, start stopped nodes, and wait for OSPF convergence")
    launch.add_argument("--timeout", type=float, default=90, help="seconds to wait for consoles and 22 Full/- neighbors")
    launch.set_defaults(handler=command_launch)
    doctor = commands.add_parser("doctor", help="read-only health check of the GNS3 server, topology, and OSPF state")
    doctor.set_defaults(handler=command_doctor)
    verify = commands.add_parser("verify", help="drive one feature or all features and write evidence")
    verify.add_argument("--feature", required=True, choices=[*FEATURES, "all"])
    verify.add_argument("--run-id", help="evidence folder name, default is a timestamp")
    verify.add_argument("--artifacts-dir", type=pathlib.Path, default=DEFAULT_ARTIFACTS_DIR, help="evidence root folder")
    verify.set_defaults(handler=command_verify)
    cleanup = commands.add_parser("cleanup", help="clear link faults and bring spec interfaces back up, keeping evidence")
    cleanup.add_argument("--stop-nodes", action="store_true", help="also stop the 18 project nodes")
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
