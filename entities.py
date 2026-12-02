from datetime import datetime, timezone
from sqlalchemy import (
    Boolean,
    Column,
    DateTime,
    Float,
    ForeignKey,
    Index,
    Integer,
    JSON,
    String,
    Text,
)
from sqlalchemy.orm import relationship
from app.database import Base


def utcnow() -> datetime:
    return datetime.now(timezone.utc)


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    email = Column(String(255), unique=True, index=True, nullable=False)
    full_name = Column(String(120), nullable=False)
    hashed_password = Column(String(255), nullable=False)
    role = Column(String(32), default="analyst", nullable=False)
    is_active = Column(Boolean, default=True, nullable=False)
    reset_token = Column(String(128), nullable=True)
    reset_token_expires_at = Column(DateTime(timezone=True), nullable=True)

    # Persistent user settings
    monitoring_enabled = Column(Boolean, default=True, nullable=False)
    scan_interval_seconds = Column(Integer, default=300, nullable=False)
    alert_min_severity = Column(String(32), default="LOW", nullable=False)
    email_notifications = Column(Boolean, default=False, nullable=False)
    theme = Column(String(32), default="cyber-dark", nullable=False)

    created_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)
    updated_at = Column(DateTime(timezone=True), default=utcnow, onupdate=utcnow, nullable=False)

    scans = relationship("NetworkScan", back_populates="user", cascade="all, delete-orphan")
    trusted_devices = relationship("TrustedDevice", back_populates="user", cascade="all, delete-orphan")
    chat_messages = relationship("ChatHistory", back_populates="user", cascade="all, delete-orphan")
    reports = relationship("SecurityReport", back_populates="user", cascade="all, delete-orphan")


class NetworkInterface(Base):
    __tablename__ = "network_interfaces"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(128), unique=True, index=True, nullable=False)
    display_name = Column(String(128), nullable=True)
    ip_address = Column(String(64), nullable=True)
    netmask = Column(String(64), nullable=True)
    subnet_cidr = Column(String(64), nullable=True)
    mac_address = Column(String(64), nullable=True)
    is_up = Column(Boolean, default=False, nullable=False)
    is_wireless = Column(Boolean, default=False, nullable=False)
    ssid = Column(String(128), nullable=True)
    security_type = Column(String(64), nullable=True)
    speed_mbps = Column(Integer, nullable=True)
    last_checked_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)


class NetworkScan(Base):
    __tablename__ = "network_scans"

    id = Column(Integer, primary_key=True, index=True)
    scan_identifier = Column(String(64), unique=True, index=True, nullable=False)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="SET NULL"), nullable=True)
    interface_name = Column(String(128), nullable=False)
    subnet_cidr = Column(String(64), nullable=False)
    ssid = Column(String(128), nullable=True)
    scan_type = Column(String(32), default="full", nullable=False)
    status = Column(String(32), default="completed", nullable=False)
    devices_found = Column(Integer, default=0, nullable=False)
    vulnerabilities_found = Column(Integer, default=0, nullable=False)
    threats_found = Column(Integer, default=0, nullable=False)
    security_score = Column(Float, default=100.0, nullable=False)
    scanner_mode = Column(String(64), default="socket+arp", nullable=False)
    notes = Column(Text, nullable=True)
    started_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)
    completed_at = Column(DateTime(timezone=True), nullable=True)

    user = relationship("User", back_populates="scans")
    history_entries = relationship("ScanHistory", back_populates="scan", cascade="all, delete-orphan")


class Device(Base):
    __tablename__ = "devices"

    id = Column(Integer, primary_key=True, index=True)
    ip_address = Column(String(64), index=True, nullable=False)
    mac_address = Column(String(64), index=True, nullable=True)
    hostname = Column(String(255), nullable=True)
    custom_name = Column(String(120), nullable=True)
    vendor = Column(String(120), nullable=True)
    device_type = Column(String(64), default="Unknown", nullable=False)
    interface_name = Column(String(128), nullable=True)
    status = Column(String(32), default="online", nullable=False)
    trust_status = Column(String(32), default="unfamiliar", nullable=False)  # trusted, unfamiliar, flagged
    open_ports = Column(JSON, default=list, nullable=False)
    os_hint = Column(String(128), nullable=True)
    first_detected_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)
    last_seen_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)

    vulnerabilities = relationship("Vulnerability", back_populates="device", cascade="all, delete-orphan")
    threats = relationship("Threat", back_populates="device", cascade="all, delete-orphan")
    alerts = relationship("Alert", back_populates="device", cascade="all, delete-orphan")

    __table_args__ = (
        Index("ix_devices_ip_mac", "ip_address", "mac_address"),
    )


class TrustedDevice(Base):
    __tablename__ = "trusted_devices"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    device_id = Column(Integer, ForeignKey("devices.id", ondelete="CASCADE"), nullable=True)
    mac_address = Column(String(64), index=True, nullable=True)
    ip_address = Column(String(64), nullable=True)
    label = Column(String(120), nullable=False)
    notes = Column(Text, nullable=True)
    trusted_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)

    user = relationship("User", back_populates="trusted_devices")


class Vulnerability(Base):
    __tablename__ = "vulnerabilities"

    id = Column(Integer, primary_key=True, index=True)
    scan_id = Column(Integer, ForeignKey("network_scans.id", ondelete="SET NULL"), nullable=True)
    device_id = Column(Integer, ForeignKey("devices.id", ondelete="CASCADE"), nullable=True)
    name = Column(String(200), nullable=False)
    category = Column(String(64), nullable=False)  # wifi_encryption, router_exposure, open_port, configuration, check_incomplete
    severity = Column(String(32), index=True, nullable=False)  # CRITICAL, HIGH, MEDIUM, LOW, INFORMATIONAL
    check_status = Column(String(32), default="detected", nullable=False)  # detected, incomplete
    description = Column(Text, nullable=False)
    evidence = Column(Text, nullable=False)
    potential_impact = Column(Text, nullable=False)
    recommended_solution = Column(Text, nullable=False)
    affected_target = Column(String(128), nullable=True)
    is_resolved = Column(Boolean, default=False, nullable=False)
    detected_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)

    device = relationship("Device", back_populates="vulnerabilities")


class Threat(Base):
    __tablename__ = "threats"

    id = Column(Integer, primary_key=True, index=True)
    scan_id = Column(Integer, ForeignKey("network_scans.id", ondelete="SET NULL"), nullable=True)
    device_id = Column(Integer, ForeignKey("devices.id", ondelete="CASCADE"), nullable=True)
    rule_id = Column(String(64), index=True, nullable=False)
    title = Column(String(200), nullable=False)
    threat_type = Column(String(64), nullable=False)  # unexpected_device, arp_anomaly, port_activity, traffic_spike, dns_anomaly, config_change
    severity = Column(String(32), index=True, nullable=False)
    confidence = Column(Float, default=0.8, nullable=False)
    source_ip = Column(String(64), nullable=True)
    target_ip = Column(String(64), nullable=True)
    evidence = Column(Text, nullable=False)
    description = Column(Text, nullable=False)
    recommended_action = Column(Text, nullable=False)
    detection_source = Column(String(64), default="metadata_monitor", nullable=False)  # scapy, pyshark, metadata_monitor
    status = Column(String(32), default="active", nullable=False)  # active, mitigated, dismissed
    detected_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)

    device = relationship("Device", back_populates="threats")


class ThreatRule(Base):
    __tablename__ = "threat_rules"

    id = Column(Integer, primary_key=True, index=True)
    rule_key = Column(String(64), unique=True, index=True, nullable=False)
    name = Column(String(160), nullable=False)
    description = Column(Text, nullable=False)
    category = Column(String(64), nullable=False)
    severity = Column(String(32), nullable=False)
    enabled = Column(Boolean, default=True, nullable=False)
    threshold_value = Column(Float, nullable=True)
    updated_at = Column(DateTime(timezone=True), default=utcnow, onupdate=utcnow, nullable=False)


class Alert(Base):
    __tablename__ = "alerts"

    id = Column(Integer, primary_key=True, index=True)
    device_id = Column(Integer, ForeignKey("devices.id", ondelete="SET NULL"), nullable=True)
    category = Column(String(64), index=True, nullable=False)  # Critical Threat, Suspicious Device, Network Vulnerability, Configuration Warning, Informational Update
    severity = Column(String(32), index=True, nullable=False)  # CRITICAL, HIGH, MEDIUM, LOW, INFORMATIONAL
    title = Column(String(200), nullable=False)
    affected_target = Column(String(128), nullable=True)
    possible_risk = Column(Text, nullable=False)
    recommended_remediation = Column(Text, nullable=False)
    evidence = Column(Text, nullable=True)
    is_read = Column(Boolean, default=False, nullable=False)
    is_resolved = Column(Boolean, default=False, nullable=False)
    detected_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)
    resolved_at = Column(DateTime(timezone=True), nullable=True)

    device = relationship("Device", back_populates="alerts")


class SecurityReport(Base):
    __tablename__ = "security_reports"

    id = Column(Integer, primary_key=True, index=True)
    report_identifier = Column(String(64), unique=True, index=True, nullable=False)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="SET NULL"), nullable=True)
    scan_identifier = Column(String(64), nullable=True)
    title = Column(String(200), nullable=False)
    ssid = Column(String(128), nullable=True)
    security_score = Column(Float, nullable=False)
    total_devices = Column(Integer, default=0, nullable=False)
    total_vulnerabilities = Column(Integer, default=0, nullable=False)
    total_threats = Column(Integer, default=0, nullable=False)
    total_alerts = Column(Integer, default=0, nullable=False)
    summary_payload = Column(JSON, default=dict, nullable=False)
    generated_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)

    user = relationship("User", back_populates="reports")


class ChatHistory(Base):
    __tablename__ = "chat_history"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    role = Column(String(20), nullable=False)  # user, assistant
    message = Column(Text, nullable=False)
    model_used = Column(String(64), nullable=True)
    context_snapshot = Column(JSON, nullable=True)
    created_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)

    user = relationship("User", back_populates="chat_messages")


class ScanHistory(Base):
    __tablename__ = "scan_history"

    id = Column(Integer, primary_key=True, index=True)
    scan_id = Column(Integer, ForeignKey("network_scans.id", ondelete="CASCADE"), nullable=False)
    event_type = Column(String(64), nullable=False)  # network_scan, vulnerability_scan, threat_analysis
    security_score = Column(Float, nullable=False)
    devices_count = Column(Integer, default=0, nullable=False)
    vulnerabilities_count = Column(Integer, default=0, nullable=False)
    threats_count = Column(Integer, default=0, nullable=False)
    details = Column(JSON, default=dict, nullable=False)
    recorded_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)

    scan = relationship("NetworkScan", back_populates="history_entries")
