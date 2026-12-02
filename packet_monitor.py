"""Packet and network metadata monitoring with Scapy/PyShark + psutil fallback."""
import shutil
import time
from typing import Any, Dict, List
import psutil
from app.utils.logger import get_logger

logger = get_logger("matrixx.packet_monitor")


def collect_traffic_telemetry(interface_name: str | None = None, sample_seconds: float = 0.5) -> Dict[str, Any]:
    """
    Collects real OS network I/O counters and active socket connections via psutil,
    plus optional bounded Scapy packet inspection when Npcap/permissions allow.
    """
    io_before = psutil.net_io_counters(pernic=True)
    time.sleep(min(max(sample_seconds, 0.2), 1.5))
    io_after = psutil.net_io_counters(pernic=True)

    bytes_sent_rate = 0.0
    bytes_recv_rate = 0.0
    packets_sent_rate = 0.0
    packets_recv_rate = 0.0
    errors_in = 0
    drops_in = 0

    target_nic = interface_name if interface_name and interface_name in io_after else None
    if target_nic and target_nic in io_before:
        b = io_before[target_nic]
        a = io_after[target_nic]
        bytes_sent_rate = (a.bytes_sent - b.bytes_sent) / sample_seconds
        bytes_recv_rate = (a.bytes_recv - b.bytes_recv) / sample_seconds
        packets_sent_rate = (a.packets_sent - b.packets_sent) / sample_seconds
        packets_recv_rate = (a.packets_recv - b.packets_recv) / sample_seconds
        errors_in = a.errin
        drops_in = a.dropin
    else:
        total_b = psutil.net_io_counters()
        bytes_sent_rate = float(total_b.bytes_sent)
        bytes_recv_rate = float(total_b.bytes_recv)
        errors_in = total_b.errin
        drops_in = total_b.dropin

    suspicious_connections: List[Dict[str, Any]] = []
    try:
        for conn in psutil.net_connections(kind="inet"):
            if conn.raddr and conn.raddr.port in {23, 4444, 5900, 3389, 1337}:
                suspicious_connections.append(
                    {
                        "local": f"{conn.laddr.ip}:{conn.laddr.port}" if conn.laddr else "unknown",
                        "remote": f"{conn.raddr.ip}:{conn.raddr.port}",
                        "status": conn.status,
                    }
                )
    except (psutil.AccessDenied, PermissionError):
        logger.debug("psutil.net_connections requires elevated privileges on this OS.")

    # Optional Scapy capture check
    packet_capture_available = False
    packet_limitation = "Raw packet capture unavailable (using psutil network metadata monitoring)."
    arp_conflicts: List[Dict[str, str]] = []

    try:
        from scapy.all import ARP, sniff  # type: ignore

        packets = sniff(
            iface=target_nic,
            filter="arp or port 53",
            timeout=1,
            count=25,
            store=True,
        )
        packet_capture_available = True
        packet_limitation = "Active Scapy packet inspection succeeded."
        seen_arp: Dict[str, str] = {}
        for pkt in packets:
            if pkt.haslayer(ARP):
                ip_src = pkt[ARP].psrc
                mac_src = pkt[ARP].hwsrc
                if ip_src in seen_arp and seen_arp[ip_src] != mac_src:
                    arp_conflicts.append(
                        {"ip": ip_src, "mac_1": seen_arp[ip_src], "mac_2": mac_src}
                    )
                seen_arp[ip_src] = mac_src
    except Exception as exc:
        tshark_present = shutil.which("tshark") is not None
        packet_limitation = (
            f"Raw packet capture unavailable ({type(exc).__name__}). "
            f"{'TShark detected but requires capture permissions.' if tshark_present else 'Install Npcap/Wireshark for raw packet capture.'} "
            "Using OS network metadata monitoring."
        )

    return {
        "bytes_sent_per_sec": round(bytes_sent_rate, 2),
        "bytes_recv_per_sec": round(bytes_recv_rate, 2),
        "packets_sent_per_sec": round(packets_sent_rate, 2),
        "packets_recv_per_sec": round(packets_recv_rate, 2),
        "errors_in": errors_in,
        "drops_in": drops_in,
        "suspicious_connections": suspicious_connections,
        "arp_conflicts": arp_conflicts,
        "packet_capture_available": packet_capture_available,
        "detection_source": "scapy" if packet_capture_available else "metadata_monitor",
        "limitation_note": packet_limitation,
    }
