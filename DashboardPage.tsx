import React, { useEffect, useState } from "react";
import {
  Activity,
  AlertTriangle,
  Clock,
  Laptop,
  Radio,
  RefreshCw,
  Shield,
  ShieldAlert,
  Wifi,
} from "lucide-react";
import {
  Area,
  AreaChart,
  Bar,
  BarChart,
  CartesianGrid,
  Cell,
  Pie,
  PieChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";
import { Link } from "react-router-dom";
import { GlassCard } from "../components/GlassCard";
import { SeverityBadge } from "../components/SeverityBadge";
import { api, getApiErrorMessage } from "../services/api";
import { DashboardData } from "../types";

const PIE_COLORS = ["#22D3EE", "#3B82F6", "#8B5CF6", "#EC4899", "#F59E0B"];

export const DashboardPage: React.FC = () => {
  const [data, setData] = useState<DashboardData | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  const loadDashboard = async () => {
    setLoading(true);
    setError(null);
    try {
      const res = await api.get<DashboardData>("/api/dashboard");
      setData(res.data);
    } catch (err) {
      setError(getApiErrorMessage(err, "Failed to load dashboard telemetry."));
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadDashboard();
  }, []);

  if (loading && !data) {
    return (
      <div className="flex items-center justify-center h-64">
        <div className="w-8 h-8 rounded-full border-2 border-cyan-400 border-t-transparent animate-spin" />
      </div>
    );
  }

  if (error) {
    return (
      <GlassCard className="border-rose-500/40">
        <p className="text-sm text-rose-300">{error}</p>
        <button
          onClick={loadDashboard}
          className="mt-3 px-4 py-2 rounded-xl bg-cyan-500/20 text-cyan-200 text-xs font-medium"
        >
          Retry
        </button>
      </GlassCard>
    );
  }

  if (!data) return null;

  const scoreColor =
    data.security_score >= 80
      ? "text-emerald-400"
      : data.security_score >= 55
      ? "text-amber-400"
      : "text-rose-400";

  return (
    <div className="space-y-6">
      <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-3">
        <div>
          <h1 className="text-2xl font-bold text-white tracking-tight">Security Operations Center</h1>
          <p className="text-xs font-mono text-slate-400">
            Mode: {data.packet_capture_mode} • Monitoring: {data.monitoring_status}
          </p>
        </div>
        <div className="flex items-center gap-2">
          <Link
            to="/scanner"
            className="px-4 py-2 rounded-xl text-xs font-semibold text-slate-950 bg-gradient-to-r from-cyan-400 to-blue-400 hover:opacity-90 transition"
          >
            Run Network Scan
          </Link>
          <button
            onClick={loadDashboard}
            className="p-2 rounded-xl bg-slate-900 border border-cyan-500/25 text-cyan-300 hover:bg-slate-800"
            aria-label="Refresh dashboard"
          >
            <RefreshCw className={`w-4 h-4 ${loading ? "animate-spin" : ""}`} />
          </button>
        </div>
      </div>

      {/* KPI Row */}
      <div className="grid grid-cols-1 sm:grid-cols-2 xl:grid-cols-4 gap-4">
        <GlassCard hoverGlow>
          <div className="flex items-center justify-between">
            <span className="text-xs font-medium text-slate-400">Wi-Fi Security Score</span>
            <Shield className="w-5 h-5 text-cyan-400" />
          </div>
          <div className={`mt-2 text-3xl font-bold font-mono ${scoreColor}`}>
            {data.security_score}
            <span className="text-sm text-slate-500 font-normal"> / 100</span>
          </div>
          <p className="mt-1 text-xs text-slate-400 truncate">
            SSID: {data.current_ssid || "Not detected / Ethernet"}
          </p>
        </GlassCard>

        <GlassCard hoverGlow>
          <div className="flex items-center justify-between">
            <span className="text-xs font-medium text-slate-400">Connected Devices</span>
            <Laptop className="w-5 h-5 text-blue-400" />
          </div>
          <div className="mt-2 text-3xl font-bold font-mono text-white">
            {data.connected_devices_count}
          </div>
          <p className="mt-1 text-xs text-slate-400 truncate">
            Interface: {data.active_interface_name || "None"} ({data.interface_status})
          </p>
        </GlassCard>

        <GlassCard hoverGlow>
          <div className="flex items-center justify-between">
            <span className="text-xs font-medium text-slate-400">Detected Threats</span>
            <Activity className="w-5 h-5 text-fuchsia-400" />
          </div>
          <div className="mt-2 text-3xl font-bold font-mono text-fuchsia-300">
            {data.detected_threats_count}
          </div>
          <p className="mt-1 text-xs text-slate-400">
            Critical Vulns: <span className="text-rose-400 font-semibold">{data.critical_vulnerabilities_count}</span>
          </p>
        </GlassCard>

        <GlassCard hoverGlow>
          <div className="flex items-center justify-between">
            <span className="text-xs font-medium text-slate-400">Active Security Alerts</span>
            <AlertTriangle className="w-5 h-5 text-amber-400" />
          </div>
          <div className="mt-2 text-3xl font-bold font-mono text-amber-300">
            {data.active_alerts_count}
          </div>
          <p className="mt-1 text-xs text-slate-400 flex items-center gap-1">
            <Clock className="w-3.5 h-3.5" />
            {data.last_scan_time
              ? `Last scan: ${new Date(data.last_scan_time).toLocaleTimeString()}`
              : "No scans run yet"}
          </p>
        </GlassCard>
      </div>

      {/* Status Strip */}
      <GlassCard className="py-3 px-4 flex flex-wrap items-center justify-between gap-4 text-xs">
        <div className="flex items-center gap-2 text-slate-300">
          <Wifi className="w-4 h-4 text-cyan-400" />
          <span>Wi-Fi Security:</span>
          <span className="font-mono text-cyan-200">{data.wifi_security_type || "Unavailable"}</span>
        </div>
        <div className="flex items-center gap-2 text-slate-300">
          <Radio className="w-4 h-4 text-emerald-400" />
          <span>Interface Status:</span>
          <span className="font-mono text-emerald-300">{data.interface_status}</span>
        </div>
        <div className="flex items-center gap-2 text-slate-300">
          <ShieldAlert className="w-4 h-4 text-purple-400" />
          <span>Telemetry Source:</span>
          <span className="font-mono text-purple-300">{data.packet_capture_mode}</span>
        </div>
      </GlassCard>

      {/* Charts Grid */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <GlassCard>
          <h2 className="text-sm font-semibold text-white mb-4">Security Score History</h2>
          <div className="h-60">
            {data.security_score_history.length === 0 ? (
              <div className="h-full flex items-center justify-center text-xs text-slate-400">
                Run a network scan to record score history.
              </div>
            ) : (
              <ResponsiveContainer width="100%" height="100%">
                <AreaChart data={data.security_score_history}>
                  <defs>
                    <linearGradient id="scoreArea" x1="0" y1="0" x2="0" y2="1">
                      <stop offset="5%" stopColor="#22D3EE" stopOpacity={0.45} />
                      <stop offset="95%" stopColor="#22D3EE" stopOpacity={0} />
                    </linearGradient>
                  </defs>
                  <CartesianGrid strokeDasharray="3 3" stroke="#1E293B" />
                  <XAxis dataKey="label" stroke="#64748B" fontSize={11} />
                  <YAxis domain={[0, 100]} stroke="#64748B" fontSize={11} />
                  <Tooltip
                    contentStyle={{
                      backgroundColor: "#0B1224",
                      borderColor: "#22D3EE44",
                      borderRadius: "12px",
                      fontSize: "12px",
                    }}
                  />
                  <Area type="monotone" dataKey="value" stroke="#22D3EE" fill="url(#scoreArea)" strokeWidth={2} />
                </AreaChart>
              </ResponsiveContainer>
            )}
          </div>
        </GlassCard>

        <GlassCard>
          <h2 className="text-sm font-semibold text-white mb-4">Vulnerability Severity Distribution</h2>
          <div className="h-60">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={data.vulnerability_severity_distribution}>
                <CartesianGrid strokeDasharray="3 3" stroke="#1E293B" />
                <XAxis dataKey="label" stroke="#64748B" fontSize={10} />
                <YAxis allowDecimals={false} stroke="#64748B" fontSize={11} />
                <Tooltip
                  contentStyle={{
                    backgroundColor: "#0B1224",
                    borderColor: "#8B5CF644",
                    borderRadius: "12px",
                    fontSize: "12px",
                  }}
                />
                <Bar dataKey="value" radius={[6, 6, 0, 0]} fill="#8B5CF6" />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </GlassCard>

        <GlassCard>
          <h2 className="text-sm font-semibold text-white mb-4">Device Trust Breakdown</h2>
          <div className="h-60">
            <ResponsiveContainer width="100%" height="100%">
              <PieChart>
                <Pie
                  data={data.device_activity}
                  dataKey="value"
                  nameKey="label"
                  cx="50%"
                  cy="50%"
                  innerRadius={48}
                  outerRadius={80}
                  paddingAngle={4}
                >
                  {data.device_activity.map((_, idx) => (
                    <Cell key={idx} fill={PIE_COLORS[idx % PIE_COLORS.length]} />
                  ))}
                </Pie>
                <Tooltip
                  contentStyle={{
                    backgroundColor: "#0B1224",
                    borderColor: "#22D3EE44",
                    borderRadius: "12px",
                    fontSize: "12px",
                  }}
                />
              </PieChart>
            </ResponsiveContainer>
          </div>
        </GlassCard>

        <GlassCard>
          <h2 className="text-sm font-semibold text-white mb-4">Threat Distribution</h2>
          <div className="h-60">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={data.threat_distribution} layout="vertical">
                <CartesianGrid strokeDasharray="3 3" stroke="#1E293B" />
                <XAxis type="number" allowDecimals={false} stroke="#64748B" fontSize={11} />
                <YAxis type="category" dataKey="label" width={120} stroke="#64748B" fontSize={10} />
                <Tooltip
                  contentStyle={{
                    backgroundColor: "#0B1224",
                    borderColor: "#EC489944",
                    borderRadius: "12px",
                    fontSize: "12px",
                  }}
                />
                <Bar dataKey="value" radius={[0, 6, 6, 0]} fill="#EC4899" />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </GlassCard>
      </div>

      {/* Recent Alerts */}
      <GlassCard>
        <div className="flex items-center justify-between mb-4">
          <h2 className="text-sm font-semibold text-white">Recent Active Alerts</h2>
          <Link to="/alerts" className="text-xs text-cyan-300 hover:underline">
            Manage All Alerts
          </Link>
        </div>
        {data.recent_alerts.length === 0 ? (
          <p className="text-xs text-slate-400 py-4">No active unresolved alerts.</p>
        ) : (
          <div className="space-y-2.5">
            {data.recent_alerts.map((alert) => (
              <div
                key={alert.id}
                className="p-3 rounded-xl bg-slate-900/70 border border-slate-800 flex flex-col sm:flex-row sm:items-center justify-between gap-2"
              >
                <div className="space-y-0.5">
                  <div className="flex items-center gap-2">
                    <SeverityBadge severity={alert.severity} />
                    <span className="text-sm font-medium text-white">{alert.title}</span>
                  </div>
                  <p className="text-xs text-slate-400">{alert.possible_risk}</p>
                </div>
                <span className="text-[11px] font-mono text-slate-500 shrink-0">
                  {new Date(alert.detected_at).toLocaleString()}
                </span>
              </div>
            ))}
          </div>
        )}
      </GlassCard>
    </div>
  );
};
