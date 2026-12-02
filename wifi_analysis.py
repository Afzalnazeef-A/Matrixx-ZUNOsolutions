"""Real Wi-Fi adapter analysis using OS-native controlled commands."""
import platform
import re
import shutil
import subprocess
from app.schemas.network import WifiStatusInfo
from app.utils.logger import get_logger

logger = get_logger("matrixx.wifi")


def get_wifi_status() -> WifiStatusInfo:
    system = platform.system().lower()
    if system == "windows":
        return _get_windows_wifi_status()
    if system == "linux":
        return _get_linux_wifi_status()
    return WifiStatusInfo(
        available=False,
        limitation_note=f"Wi-Fi adapter inspection is not implemented for OS '{platform.system()}'.",
    )


def _get_windows_wifi_status() -> WifiStatusInfo:
    netsh_path = shutil.which("netsh")
    if not netsh_path:
        return WifiStatusInfo(
            available=False,
            limitation_note="Windows 'netsh' utility was not found on PATH.",
        )
    try:
        proc = subprocess.run(
            [netsh_path, "wlan", "show", "interfaces"],
            capture_output=True,
            text=True,
            timeout=5,
            shell=False,
            check=False,
        )
        output = proc.stdout or ""
        if proc.returncode != 0 or "There is no wireless interface" in output:
            return WifiStatusInfo(
                available=False,
                limitation_note="No active wireless interface detected via Windows WLAN AutoConfig.",
            )

        def _extract(label: str) -> str | None:
            match = re.search(rf"^\s*{re.escape(label)}\s*:\s*(.+)$", output, re.MULTILINE | re.IGNORECASE)
            return match.group(1).strip() if match else None

        state = _extract("State")
        ssid = _extract("SSID")
        bssid = _extract("BSSID") or _extract("AP BSSID")
        auth = _extract("Authentication")
        cipher = _extract("Cipher")
        radio = _extract("Radio type")
        channel = _extract("Channel")
        iface = _extract("Name")
        signal_raw = _extract("Signal")
        signal_pct = None
        if signal_raw:
            sig_match = re.search(r"(\d+)%", signal_raw)
            if sig_match:
                signal_pct = int(sig_match.group(1))

        if state and state.lower() != "connected":
            return WifiStatusInfo(
                available=False,
                interface_name=iface,
                limitation_note=f"Wireless adapter '{iface or 'Wi-Fi'}' is currently {state}.",
            )

        return WifiStatusInfo(
            available=bool(ssid),
            ssid=ssid,
            bssid=bssid,
            authentication=auth,
            cipher=cipher,
            signal_percent=signal_pct,
            channel=channel,
            radio_type=radio,
            interface_name=iface,
            limitation_note=None if ssid else "Connected Wi-Fi SSID could not be read from netsh output.",
        )
    except Exception as exc:
        logger.warning("Windows Wi-Fi inspection failed: %s", exc)
        return WifiStatusInfo(
            available=False,
            limitation_note=f"Unable to query Windows Wi-Fi status: {exc}",
        )


def _get_linux_wifi_status() -> WifiStatusInfo:
    nmcli_path = shutil.which("nmcli")
    if nmcli_path:
        try:
            proc = subprocess.run(
                [nmcli_path, "-t", "-f", "ACTIVE,SSID,BSSID,CHAN,SIGNAL,SECURITY", "dev", "wifi"],
                capture_output=True,
                text=True,
                timeout=5,
                shell=False,
                check=False,
            )
            for line in (proc.stdout or "").splitlines():
                if line.startswith("yes:"):
                    parts = line.split(":")
                    # nmcli escapes colons in BSSID with \:
                    ssid = parts[1] if len(parts) > 1 else None
                    security = parts[-1] if len(parts) >= 6 else None
                    signal_str = parts[-2] if len(parts) >= 6 else None
                    channel = parts[-3] if len(parts) >= 6 else None
                    return WifiStatusInfo(
                        available=bool(ssid),
                        ssid=ssid or None,
                        authentication=security or "Open/Unknown",
                        signal_percent=int(signal_str) if signal_str and signal_str.isdigit() else None,
                        channel=channel,
                    )
        except Exception as exc:
            logger.debug("nmcli inspection failed: %s", exc)

    return WifiStatusInfo(
        available=False,
        limitation_note="No active Wi-Fi connection metadata available on this interface.",
    )
