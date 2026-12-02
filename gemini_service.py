"""Google Gemini AI Security Assistant service grounded in live MATRIXX DB findings."""
import json
from typing import Any, Dict, Tuple
from sqlalchemy.orm import Session
from app.config import get_settings
from app.models.entities import Alert, Device, NetworkScan, Threat, Vulnerability
from app.utils.logger import get_logger

logger = get_logger("matrixx.gemini")
settings = get_settings()


def build_security_context(db: Session) -> Dict[str, Any]:
    latest_scan = db.query(NetworkScan).order_by(NetworkScan.started_at.desc()).first()
    devices = db.query(Device).order_by(Device.last_seen_at.desc()).limit(30).all()
    vulns = (
        db.query(Vulnerability)
        .filter(Vulnerability.is_resolved == False)  # noqa: E712
        .order_by(Vulnerability.detected_at.desc())
        .limit(25)
        .all()
    )
    threats = (
        db.query(Threat)
        .filter(Threat.status == "active")
        .order_by(Threat.detected_at.desc())
        .limit(20)
        .all()
    )
    alerts = (
        db.query(Alert)
        .filter(Alert.is_resolved == False)  # noqa: E712
        .order_by(Alert.detected_at.desc())
        .limit(20)
        .all()
    )

    return {
        "latest_scan": {
            "scan_identifier": latest_scan.scan_identifier,
            "ssid": latest_scan.ssid,
            "subnet_cidr": latest_scan.subnet_cidr,
            "security_score": latest_scan.security_score,
            "scanner_mode": latest_scan.scanner_mode,
            "started_at": latest_scan.started_at.isoformat(),
        }
        if latest_scan
        else None,
        "devices_count": len(devices),
        "devices": [
            {
                "ip": d.ip_address,
                "mac": d.mac_address,
                "hostname": d.hostname or d.custom_name,
                "vendor": d.vendor,
                "trust_status": d.trust_status,
                "open_ports": d.open_ports,
            }
            for d in devices
        ],
        "vulnerabilities": [
            {
                "name": v.name,
                "severity": v.severity,
                "check_status": v.check_status,
                "target": v.affected_target,
                "evidence": v.evidence,
                "recommended_solution": v.recommended_solution,
            }
            for v in vulns
        ],
        "active_threats": [
            {
                "title": t.title,
                "severity": t.severity,
                "type": t.threat_type,
                "source_ip": t.source_ip,
                "evidence": t.evidence,
                "recommended_action": t.recommended_action,
            }
            for t in threats
        ],
        "unresolved_alerts_count": len(alerts),
    }


def ask_matrixx_assistant(
    db: Session,
    user_message: str,
    include_live_context: bool = True,
) -> Tuple[str, str, bool, Dict[str, Any]]:
    """
    Returns (reply_text, model_used, gemini_configured, context_snapshot).
    """
    context_snapshot = build_security_context(db) if include_live_context else {}
    api_key = (settings.GEMINI_API_KEY or "").strip()
    gemini_configured = bool(api_key)

    system_instruction = (
        "You are MATRIXX AI, a senior cybersecurity and Wi-Fi security assistant embedded inside the MATRIXX platform. "
        "CRITICAL RULES:\n"
        "1. Only reference scan findings, devices, vulnerabilities, threats, and alerts present in the provided MATRIXX_CONTEXT JSON.\n"
        "2. NEVER invent scan results, fake IPs/MACs, or claim a threat was detected unless it is explicitly in MATRIXX_CONTEXT.\n"
        "3. If MATRIXX_CONTEXT shows no scans yet or incomplete checks, state that clearly and guide the user to run a scan.\n"
        "4. Explain security concepts in clear, actionable, non-alarmist language.\n"
        "5. Never provide instructions for unauthorized network attacks or Wi-Fi cracking."
    )

    if gemini_configured:
        try:
            from google import genai
            from google.genai import types

            client = genai.Client(api_key=api_key)
            prompt = (
                f"MATRIXX_CONTEXT:\n{json.dumps(context_snapshot, indent=2, default=str)}\n\n"
                f"USER_QUESTION:\n{user_message}"
            )
            response = client.models.generate_content(
                model=settings.GEMINI_MODEL,
                contents=prompt,
                config=types.GenerateContentConfig(
                    system_instruction=system_instruction,
                    temperature=0.3,
                ),
            )
            reply = (response.text or "").strip()
            if reply:
                return reply, settings.GEMINI_MODEL, True, context_snapshot
        except Exception as exc:
            logger.warning("Gemini API call failed, falling back to local grounded summary: %s", exc)
            fallback = _local_grounded_fallback(user_message, context_snapshot, error_note=str(exc))
            return fallback, "local-grounded-fallback", True, context_snapshot

    reply = _local_grounded_fallback(
        user_message,
        context_snapshot,
        error_note="GEMINI_API_KEY is not configured in backend/.env.",
    )
    return reply, "local-grounded-fallback", False, context_snapshot


def _local_grounded_fallback(
    user_message: str,
    ctx: Dict[str, Any],
    error_note: str,
) -> str:
    scan = ctx.get("latest_scan")
    vulns = ctx.get("vulnerabilities", [])
    threats = ctx.get("active_threats", [])
    devices = ctx.get("devices", [])

    lines = [
        f"**MATRIXX Grounded Analysis** *(Gemini API unavailable: {error_note})*",
        "",
    ]
    if not scan:
        lines.append(
            "- **Current Telemetry:** No network scans have been recorded yet. "
            "Open **Network Scanner** and run an authorized local scan to populate live evidence."
        )
    else:
        lines.append(
            f"- **Latest Scan (`{scan['scan_identifier']}`):** Subnet `{scan['subnet_cidr']}`, "
            f"SSID `{scan.get('ssid') or 'Unavailable'}`, Security Score **{scan['security_score']}/100**."
        )
        lines.append(f"- **Discovered Devices:** {len(devices)} device(s) recorded.")
        lines.append(f"- **Open Vulnerabilities:** {len(vulns)} finding(s).")
        lines.append(f"- **Active Threats:** {len(threats)} active item(s).")

        if vulns:
            lines.append("")
            lines.append("**Top Recorded Findings:**")
            for v in vulns[:4]:
                lines.append(f"- **[{v['severity']}] {v['name']}** (`{v['target']}`): {v['recommended_solution']}")

        if threats:
            lines.append("")
            lines.append("**Active Threat Signals:**")
            for t in threats[:3]:
                lines.append(f"- **[{t['severity']}] {t['title']}**: {t['recommended_action']}")

    lines.append("")
    lines.append(
        "To enable full natural-language Gemini Flash explanations, set `GEMINI_API_KEY` in `backend/.env` and restart the backend."
    )
    return "\n".join(lines)
