from typing import Optional

# Common IEEE OUI prefixes for local offline vendor resolution
OUI_PREFIXES = {
    "00:1A:2B": "Ayecom Technology",
    "00:50:56": "VMware, Inc.",
    "00:0C:29": "VMware, Inc.",
    "08:00:27": "Oracle VirtualBox",
    "00:15:5D": "Microsoft Hyper-V",
    "B8:27:EB": "Raspberry Pi Foundation",
    "DC:A6:32": "Raspberry Pi Trading",
    "E4:5F:01": "Raspberry Pi Trading",
    "3C:22:FB": "Apple, Inc.",
    "F0:18:98": "Apple, Inc.",
    "A4:83:E7": "Apple, Inc.",
    "28:CF:E9": "Apple, Inc.",
    "AC:BC:32": "Apple, Inc.",
    "D8:3A:DD": "Raspberry Pi Trading",
    "00:1B:63": "Apple, Inc.",
    "54:27:1E": "AzureWave Technology",
    "48:2C:A0": "Xiaomi Communications",
    "64:CC:2E": "Xiaomi Communications",
    "F4:F5:D8": "Google, Inc.",
    "54:60:09": "Google, Inc.",
    "30:FD:38": "Google, Inc.",
    "A4:77:33": "Google, Inc.",
    "00:17:88": "Philips Lighting",
    "18:B4:30": "Nest Labs",
    "B0:BE:76": "TP-Link Technologies",
    "50:C7:BF": "TP-Link Technologies",
    "C0:25:E9": "TP-Link Technologies",
    "E8:94:F6": "TP-Link Technologies",
    "00:1D:AA": "DrayTek Corp.",
    "00:1E:58": "D-Link Corporation",
    "C8:D7:19": "Cisco-Linksys",
    "00:18:F8": "Cisco-Linksys",
    "20:AA:4B": "Cisco-Linksys",
    "00:26:F2": "NETGEAR",
    "A0:40:A0": "NETGEAR",
    "2C:B0:5D": "NETGEAR",
    "04:D9:F5": "ASUSTek Computer",
    "AC:9E:17": "ASUSTek Computer",
    "38:D5:47": "ASUSTek Computer",
    "70:8B:CD": "ASUSTek Computer",
    "00:24:D7": "Intel Corporate",
    "3C:97:0E": "Wistron InfoComm",
    "8C:8D:28": "Intel Corporate",
    "A0:A8:CD": "Intel Corporate",
    "00:E0:4C": "Realtek Semiconductor",
    "52:54:00": "QEMU / KVM Virtual NIC",
    "EC:FA:BC": "Espressif Inc. (IoT)",
    "24:0A:C4": "Espressif Inc. (IoT)",
    "A4:CF:12": "Espressif Inc. (IoT)",
}


def lookup_vendor(mac_address: Optional[str]) -> str:
    if not mac_address:
        return "Unavailable (MAC not exposed)"
    normalized = mac_address.strip().upper().replace("-", ":")
    parts = normalized.split(":")
    if len(parts) < 3:
        return "Unknown Vendor"
    prefix = ":".join(parts[:3])
    return OUI_PREFIXES.get(prefix, "Unknown Vendor")
