"""Security report builder and ReportLab PDF exporter."""
from datetime import datetime, timezone
from io import BytesIO
import uuid
from typing import Optional
from reportlab.lib import colors
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle
from sqlalchemy.orm import Session
from app.models.entities import Alert, Device, NetworkScan, SecurityReport, Threat, Vulnerability


def generate_security_report(
    db: Session,
    *,
    user_id: Optional[int],
    title: Optional[str] = None,
    scan_identifier: Optional[str] = None,
) -> SecurityReport:
    if scan_identifier:
        scan = db.query(NetworkScan).filter(NetworkScan.scan_identifier == scan_identifier).first()
    else:
        scan = db.query(NetworkScan).order_by(NetworkScan.started_at.desc()).first()

    devices = db.query(Device).order_by(Device.last_seen_at.desc()).all()
    vulns = db.query(Vulnerability).order_by(Vulnerability.detected_at.desc()).all()
    threats = db.query(Threat).order_by(Threat.detected_at.desc()).all()
    alerts = db.query(Alert).order_by(Alert.detected_at.desc()).limit(50).all()
    score_history = (
        db.query(NetworkScan)
        .order_by(NetworkScan.started_at.desc())
        .limit(10)
        .all()
    )

    score = scan.security_score if scan else 100.0
    report_id = f"MX-RPT-{uuid.uuid4().hex[:8].upper()}"

    summary_payload = {
        "scan_identifier": scan.scan_identifier if scan else None,
        "subnet_cidr": scan.subnet_cidr if scan else None,
        "scanner_mode": scan.scanner_mode if scan else None,
        "vulnerability_breakdown": {
            sev: sum(1 for v in vulns if v.severity == sev and v.check_status == "detected")
            for sev in ["CRITICAL", "HIGH", "MEDIUM", "LOW", "INFORMATIONAL"]
        },
        "incomplete_checks": sum(1 for v in vulns if v.check_status == "incomplete"),
        "devices": [
            {
                "ip_address": d.ip_address,
                "mac_address": d.mac_address or "N/A",
                "hostname": d.custom_name or d.hostname or "Unknown",
                "vendor": d.vendor or "Unknown",
                "trust_status": d.trust_status,
                "open_ports": d.open_ports or [],
            }
            for d in devices[:30]
        ],
        "vulnerabilities": [
            {
                "name": v.name,
                "severity": v.severity,
                "check_status": v.check_status,
                "affected_target": v.affected_target or "Network",
                "recommended_solution": v.recommended_solution,
            }
            for v in vulns[:30]
        ],
        "recent_alerts": [
            {
                "title": a.title,
                "severity": a.severity,
                "category": a.category,
                "is_resolved": a.is_resolved,
                "detected_at": a.detected_at.isoformat(),
            }
            for a in alerts[:20]
        ],
        "score_history": [
            {
                "scan_identifier": s.scan_identifier,
                "security_score": s.security_score,
                "started_at": s.started_at.isoformat(),
            }
            for s in reversed(score_history)
        ],
    }

    report = SecurityReport(
        report_identifier=report_id,
        user_id=user_id,
        scan_identifier=scan.scan_identifier if scan else None,
        title=title or f"MATRIXX Wi-Fi Security Assessment ({datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M UTC')})",
        ssid=scan.ssid if scan else None,
        security_score=score,
        total_devices=len(devices),
        total_vulnerabilities=sum(1 for v in vulns if v.check_status == "detected"),
        total_threats=sum(1 for t in threats if t.status == "active"),
        total_alerts=len(alerts),
        summary_payload=summary_payload,
    )
    db.add(report)
    db.commit()
    db.refresh(report)
    return report


def render_report_pdf(report: SecurityReport) -> bytes:
    buffer = BytesIO()
    doc = SimpleDocTemplate(
        buffer,
        pagesize=letter,
        rightMargin=40,
        leftMargin=40,
        topMargin=42,
        bottomMargin=42,
    )
    styles = getSampleStyleSheet()
    title_style = ParagraphStyle(
        "MatrixxTitle",
        parent=styles["Heading1"],
        fontSize=18,
        textColor=colors.HexColor("#0F172A"),
        spaceAfter=6,
    )
    h2_style = ParagraphStyle(
        "MatrixxH2",
        parent=styles["Heading2"],
        fontSize=13,
        textColor=colors.HexColor("#0284C7"),
        spaceBefore=14,
        spaceAfter=6,
    )
    body_style = styles["BodyText"]

    elements = [
        Paragraph("MATRIXX Security Assessment Report", title_style),
        Paragraph(
            f"<b>Report ID:</b> {report.report_identifier} &nbsp;|&nbsp; "
            f"<b>Scan ID:</b> {report.scan_identifier or 'N/A'} &nbsp;|&nbsp; "
            f"<b>Generated:</b> {report.generated_at.strftime('%Y-%m-%d %H:%M:%S UTC')}",
            body_style,
        ),
        Paragraph(
            f"<b>Network SSID:</b> {report.ssid or 'Unavailable'} &nbsp;|&nbsp; "
            f"<b>Security Score:</b> {report.security_score:.1f} / 100",
            body_style,
        ),
        Spacer(1, 12),
    ]

    summary_table = Table(
        [
            ["Metric", "Value"],
            ["Discovered Devices", str(report.total_devices)],
            ["Detected Vulnerabilities", str(report.total_vulnerabilities)],
            ["Active Threats", str(report.total_threats)],
            ["Recorded Alerts", str(report.total_alerts)],
        ],
        colWidths=[240, 260],
    )
    summary_table.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#0F172A")),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#CBD5E1")),
                ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                ("PADDING", (0, 0), (-1, -1), 6),
            ]
        )
    )
    elements.append(summary_table)

    payload = report.summary_payload or {}

    # Vulnerabilities
    elements.append(Paragraph("Vulnerability Findings", h2_style))
    vulns = payload.get("vulnerabilities", [])
    if not vulns:
        elements.append(Paragraph("No vulnerabilities recorded in this assessment.", body_style))
    else:
        vuln_rows = [["Severity", "Status", "Finding", "Target"]]
        for v in vulns[:15]:
            vuln_rows.append([
                v.get("severity", ""),
                v.get("check_status", ""),
                v.get("name", "")[:48],
                v.get("affected_target", "")[:24],
            ])
        vt = Table(vuln_rows, colWidths=[80, 75, 225, 120])
        vt.setStyle(
            TableStyle(
                [
                    ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1E293B")),
                    ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                    ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#CBD5E1")),
                    ("FONTSIZE", (0, 0), (-1, -1), 8.5),
                    ("PADDING", (0, 0), (-1, -1), 5),
                ]
            )
        )
        elements.append(vt)

    # Devices
    elements.append(Paragraph("Connected & Discovered Devices", h2_style))
    devices = payload.get("devices", [])
    if not devices:
        elements.append(Paragraph("No devices discovered yet.", body_style))
    else:
        dev_rows = [["IP Address", "MAC Address", "Hostname", "Trust", "Open Ports"]]
        for d in devices[:15]:
            dev_rows.append([
                d.get("ip_address", ""),
                d.get("mac_address", "N/A"),
                str(d.get("hostname", "Unknown"))[:22],
                d.get("trust_status", "unfamiliar"),
                ", ".join(map(str, d.get("open_ports", [])[:6])) or "None",
            ])
        dt = Table(dev_rows, colWidths=[95, 110, 125, 75, 95])
        dt.setStyle(
            TableStyle(
                [
                    ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1E293B")),
                    ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                    ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#CBD5E1")),
                    ("FONTSIZE", (0, 0), (-1, -1), 8.5),
                    ("PADDING", (0, 0), (-1, -1), 5),
                ]
            )
        )
        elements.append(dt)

    doc.build(elements)
    return buffer.getvalue()
