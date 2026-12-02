"""Authorized local network discovery using psutil, Nmap (if installed), Scapy/ARP, and sockets."""
import concurrent.futures
import ipaddress
import platform
import re
import shutil
import socket
import subprocess
from typing import Any, Dict, List, Optional, Tuple
import psutil
from app.config import get_settings
from app.schemas.network import NetworkCapabilitiesResponse, NetworkInterfaceInfo
from app.services.wifi_analysis import get_wifi_status
from app.utils.logger import get_logger
from app.utils.oui_lookup import lookup_vendor

logger = get_logger("matrixx.discovery")
settings = get_settings()

COMMON_AUDIT_PORTS = [21, 22, 23, 53, 80, 135, 139, 443, 445, 554, 1883, 3389, 5900, 8000, 8080, 8443]


def get_system_capabilities() -> NetworkCapabilitiesResponse:
    nmap_available = shutil.which("nmap") is not None
    tshark_available = shutil.which("tshark") is not None

    scapy_available = False
    try:
        import scapy.all  # noqa: F401
        scapy_available = True
    except Exception:
        scapy_available = False

    pyshark_available = False
    try:
        import pyshark  # noqa: F401
        pyshark_available = True and tshark_available
    except Exception:
        pyshark_available = False

    if scapy_available or pyshark_available:
        mode = "scapy+metadata" if scapy_available else "pyshark+metadata"
    else:
        mode = "metadata_fallback"

    npcap_hint = (
        "On Windows 11, install Npcap (with WinPcap API-compatible mode) and run as Administrator for raw packet capture."
        if platform.system().lower() == "windows"
        else "Run with CAP_NET_RAW or root privileges for raw packet capture."
    )

    return NetworkCapabilitiesResponse(
        os_platform=f"{platform.system()} {platform.release()}",
        nmap_available=nmap_available,
        scapy_available=scapy_available,
        pyshark_available=pyshark_available,
        tshark_available=tshark_available,
        npcap_hint=npcap_hint,
        packet_capture_mode=mode,
    )


def list_network_interfaces() -> List[NetworkInterfaceInfo]:
    addrs = psutil.net_if_addrs()
    stats = psutil.net_if_stats()
    wifi = get_wifi_status()
    interfaces: List[NetworkInterfaceInfo] = []

    for iface_name, addr_list in addrs.items():
        ip_addr: Optional[str] = None
        netmask: Optional[str] = None
        mac_addr: Optional[str] = None
        subnet_cidr: Optional[str] = None

        for addr in addr_list:
            if addr.family == socket.AF_INET and not addr.address.startswith("127."):
                ip_addr = addr.address
                netmask = addr.netmask
            elif hasattr(psutil, "AF_LINK") and addr.family == psutil.AF_LINK:
                mac_addr = addr.address
            elif getattr(socket, "AF_PACKET", None) == addr.family:
                mac_addr = addr.address

        if not ip_addr:
            continue

        if ip_addr and netmask:
            try:
                net = ipaddress.IPv4Network(f"{ip_addr}/{netmask}", strict=False)
                subnet_cidr = str(net)
            except ValueError:
                subnet_cidr = None

        stat = stats.get(iface_name)
        is_up = bool(stat.isup) if stat else False
        speed_mbps = int(stat.speed) if stat and stat.speed > 0 else None

        lower_name = iface_name.lower()
        is_wireless = any(k in lower_name for k in ("wi-fi", "wifi", "wlan", "wireless", "wlp")) or (
            wifi.interface_name is not None and wifi.interface_name.lower() == lower_name
        )

        interfaces.append(
            NetworkInterfaceInfo(
                name=iface_name,
                display_name=iface_name,
                ip_address=ip_addr,
                netmask=netmask,
                subnet_cidr=subnet_cidr,
                mac_address=mac_addr,
                is_up=is_up,
                is_wireless=is_wireless,
                ssid=wifi.ssid if is_wireless and wifi.available else None,
                security_type=wifi.authentication if is_wireless and wifi.available else None,
                speed_mbps=speed_mbps,
            )
        )

    return interfaces


def _read_arp_table() -> Dict[str, str]:
    """Reads OS ARP cache safely without shell=True."""
    arp_map: Dict[str, str] = {}
    arp_bin = shutil.which("arp")
    if not arp_bin:
        return arp_map
    try:
        proc = subprocess.run(
            [arp_bin, "-a"],
            capture_output=True,
            text=True,
            timeout=5,
            shell=False,
            check=False,
        )
        pattern = re.compile(r"(\d{1,3}(?:\.\d{1,3}){3})\s+([0-9a-fA-F:\-]{11,17})")
        for line in (proc.stdout or "").splitlines():
            match = pattern.search(line)
            if match:
                ip = match.group(1)
                mac = match.group(2).replace("-", ":").upper()
                if mac != "FF:FF:FF:FF:FF:FF":
                    arp_map[ip] = mac
    except Exception as exc:
        logger.debug("ARP table read failed: %s", exc)
    return arp_map


def _probe_host_ports(ip: str, ports: List[int], timeout: float = 0.35) -> List[int]:
    open_ports: List[int] = []
    for port in ports:
        try:
            with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
                sock.settimeout(timeout)
                if sock.connect_ex((ip, port)) == 0:
                    open_ports.append(port)
        except OSError:
            continue
    return open_ports


def _resolve_hostname(ip: str) -> Optional[str]:
    try:
        name, _, _ = socket.gethostbyaddr(ip)
        return name
    except Exception:
        return None


def _nmap_discover(subnet_cidr: str, port_scan: bool) -> Tuple[List[Dict[str, Any]], str] | None:
    nmap_bin = shutil.which("nmap")
    if not nmap_bin:
        return None
    try:
        import nmap  # python-nmap

        scanner = nmap.PortScanner()
        args = "-sn" if not port_scan else "-sT --top-ports 50 -T4"
        scanner.scan(hosts=subnet_cidr, arguments=args)
        results: List[Dict[str, Any]] = []
        for host in scanner.all_hosts():
            state = scanner[host].state()
            if state != "up":
                continue
            addresses = scanner[host].get("addresses", {})
            mac = addresses.get("mac")
            if mac:
                mac = mac.upper()
            hostnames = scanner[host].hostnames()
            hostname = hostnames[0]["name"] if hostnames and hostnames[0].get("name") else None
            vendor_map = scanner[host].get("vendor", {})
            vendor = vendor_map.get(mac) if mac and vendor_map else lookup_vendor(mac)

            open_ports: List[int] = []
            if "tcp" in scanner[host]:
                for port_num, port_data in scanner[host]["tcp"].items():
                    if port_data.get("state") == "open":
                        open_ports.append(int(port_num))

            results.append(
                {
                    "ip_address": host,
                    "mac_address": mac,
                    "hostname": hostname or _resolve_hostname(host),
                    "vendor": vendor or lookup_vendor(mac),
                    "open_ports": sorted(open_ports),
                    "status": "online",
                }
            )
        return results, "nmap"
    except Exception as exc:
        logger.warning("Nmap scan failed, falling back to socket+ARP discovery: %s", exc)
        return None


def discover_local_devices(
    subnet_cidr: str,
    local_ip: Optional[str] = None,
    port_scan: bool = True,
) -> Tuple[List[Dict[str, Any]], str, Optional[str]]:
    """
    Discovers devices on an authorized local IPv4 subnet.
    Returns (devices, scanner_mode, note).
    """
    nmap_res = _nmap_discover(subnet_cidr, port_scan)
    if nmap_res is not None:
        devices, mode = nmap_res
        return devices, mode, None

    # Fallback: ARP cache + bounded concurrent socket probe
    arp_map = _read_arp_table()
    network = ipaddress.IPv4Network(subnet_cidr, strict=False)
    hosts = [str(ip) for ip in network.hosts()][:254]

    # Always include local_ip and ARP entries belonging to this subnet
    candidate_ips = set(arp_map.keys())
    if local_ip:
        candidate_ips.add(local_ip)

    def _quick_ping_or_probe(ip: str) -> Optional[str]:
        if ip in candidate_ips:
            return ip
        for p in (80, 443, 445, 22, 53):
            try:
                with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
                    s.settimeout(0.18)
                    if s.connect_ex((ip, p)) == 0:
                        return ip
            except OSError:
                pass
        return None

    active_ips: set[str] = set()
    with concurrent.futures.ThreadPoolExecutor(max_workers=32) as pool:
        for found in pool.map(_quick_ping_or_probe, hosts):
            if found:
                active_ips.add(found)

    # Refresh ARP table after probes
    arp_map.update(_read_arp_table())

    discovered: List[Dict[str, Any]] = []
    for ip in sorted(active_ips, key=lambda x: ipaddress.IPv4Address(x)):
        mac = arp_map.get(ip)
        ports = _probe_host_ports(ip, COMMON_AUDIT_PORTS, timeout=0.22) if port_scan else []
        discovered.append(
            {
                "ip_address": ip,
                "mac_address": mac,
                "hostname": _resolve_hostname(ip),
                "vendor": lookup_vendor(mac),
                "open_ports": ports,
                "status": "online",
            }
        )

    note = (
        "Nmap was not found on PATH; discovery used OS ARP cache and TCP socket probing. "
        "Install Nmap for deeper OS/service fingerprinting."
    )
    return discovered, "socket+arp_fallback", note
