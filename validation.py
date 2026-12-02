import ipaddress
import re
from fastapi import HTTPException, status

INTERFACE_NAME_PATTERN = re.compile(r"^[a-zA-Z0-9 _\-\.\(\)\{\}]{1,128}$")


def validate_subnet_cidr(subnet: str) -> str:
    try:
        network = ipaddress.ip_network(subnet.strip(), strict=False)
        if network.version != 4:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Only IPv4 subnets are supported for local discovery.",
            )
        if network.prefixlen < 20:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Subnet prefix must be /20 or smaller (e.g., /24) to prevent oversized scans.",
            )
        return str(network)
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Invalid subnet CIDR: {subnet}",
        ) from exc


def validate_ip_address(ip: str) -> str:
    try:
        addr = ipaddress.ip_address(ip.strip())
        return str(addr)
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Invalid IP address: {ip}",
        ) from exc


def validate_interface_name(name: str) -> str:
    cleaned = name.strip()
    if not INTERFACE_NAME_PATTERN.match(cleaned):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid network interface name.",
        )
    return cleaned
