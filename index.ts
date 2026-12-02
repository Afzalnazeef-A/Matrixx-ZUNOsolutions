export type Severity = "CRITICAL" | "HIGH" | "MEDIUM" | "LOW" | "INFORMATIONAL";

export interface User {
  id: number;
  email: string;
  full_name: string;
  role: string;
  is_active: boolean;
  monitoring_enabled: boolean;
  scan_interval_seconds: number;
  alert_min_severity: Severity;
  email_notifications: boolean;
  theme: string;
  created_at: string;
}

export interface ChartPoint {
  label: string;
  value: number;
  secondary?: number | null;
}

export interface AlertItem {
  id: number;
  device_id?: number | null;
  category: string;
  severity: Severity;
  title: string;
  affected_target?: string | null;
  possible_risk: string;
  recommended_remediation: string;
  evidence?: string | null;
  is_read: boolean;
  is_resolved: boolean;
  detected_at: string;
  resolved_at?: string | null;
}

export interface DashboardData {
  security_score: number;
  current_ssid?: string | null;
  wifi_security_type?: string | null;
  interface_status: string;
  active_interface_name?: string | null;
  connected_devices_count: number;
  detected_threats_count: number;
  critical_vulnerabilities_count: number;
  active_alerts_count: number;
  last_scan_time?: string | null;
  monitoring_status: string;
  packet_capture_mode: string;
  threat_distribution: ChartPoint[];
  device_activity: ChartPoint[];
  security_score_history: ChartPoint[];
  vulnerability_severity_distribution: ChartPoint[];
  recent_alerts: AlertItem[];
}

export interface NetworkInterfaceInfo {
  name: string;
  display_name?: string | null;
  ip_address?: string | null;
  netmask?: string | null;
  subnet_cidr?: string | null;
  mac_address?: string | null;
  is_up: boolean;
  is_wireless: boolean;
  ssid?: string | null;
  security_type?: string | null;
  speed_mbps?: number | null;
}

export interface WifiStatusInfo {
  available: boolean;
  ssid?: string | null;
  bssid?: string | null;
  authentication?: string | null;
  cipher?: string | null;
  signal_percent?: number | null;
  channel?: string | null;
  radio_type?: string | null;
  interface_name?: string | null;
  limitation_note?: string | null;
}

export interface NetworkCapabilities {
  os_platform: string;
  nmap_available: boolean;
  scapy_available: boolean;
  pyshark_available: boolean;
  tshark_available: boolean;
  npcap_hint: string;
  packet_capture_mode: string;
}

export interface NetworkScanSummary {
  scan_identifier: string;
  interface_name: string;
  subnet_cidr: string;
  ssid?: string | null;
  status: string;
  devices_found: number;
  vulnerabilities_found: number;
  threats_found: number;
  security_score: number;
  scanner_mode: string;
  notes?: string | null;
  started_at: string;
  completed_at?: string | null;
}

export interface DeviceItem {
  id: number;
  ip_address: string;
  mac_address?: string | null;
  hostname?: string | null;
  custom_name?: string | null;
  vendor?: string | null;
  device_type: string;
  interface_name?: string | null;
  status: string;
  trust_status: "trusted" | "unfamiliar" | "flagged";
  open_ports: number[];
  os_hint?: string | null;
  first_detected_at: string;
  last_seen_at: string;
}

export interface VulnerabilityItem {
  id: number;
  scan_id?: number | null;
  device_id?: number | null;
  name: string;
  category: string;
  severity: Severity;
  check_status: "detected" | "incomplete";
  description: string;
  evidence: string;
  potential_impact: string;
  recommended_solution: string;
  affected_target?: string | null;
  is_resolved: boolean;
  detected_at: string;
}

export interface ThreatItem {
  id: number;
  scan_id?: number | null;
  device_id?: number | null;
  rule_id: string;
  title: string;
  threat_type: string;
  severity: Severity;
  confidence: number;
  source_ip?: string | null;
  target_ip?: string | null;
  evidence: string;
  description: string;
  recommended_action: string;
  detection_source: string;
  status: "active" | "mitigated" | "dismissed";
  detected_at: string;
}

export interface ThreatRuleItem {
  id: number;
  rule_key: string;
  name: string;
  description: string;
  category: string;
  severity: Severity;
  enabled: boolean;
  threshold_value?: number | null;
  updated_at: string;
}

export interface SecurityReportItem {
  id: number;
  report_identifier: string;
  scan_identifier?: string | null;
  title: string;
  ssid?: string | null;
  security_score: number;
  total_devices: number;
  total_vulnerabilities: number;
  total_threats: number;
  total_alerts: number;
  summary_payload: Record<string, unknown>;
  generated_at: string;
}

export interface ChatMessageItem {
  id: number;
  role: "user" | "assistant";
  message: string;
  model_used?: string | null;
  gemini_configured?: boolean;
  created_at: string;
}

export interface UserSettings {
  full_name: string;
  email: string;
  monitoring_enabled: boolean;
  scan_interval_seconds: number;
  alert_min_severity: Severity;
  email_notifications: boolean;
  theme: string;
  gemini_configured: boolean;
  gemini_model: string;
}
