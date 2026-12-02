import React, { useEffect, useState } from "react";
import { Flag, Laptop, ShieldCheck, ShieldOff, X } from "lucide-react";
import { GlassCard } from "../components/GlassCard";
import { SeverityBadge } from "../components/SeverityBadge";
import { api, getApiErrorMessage } from "../services/api";
import { DeviceItem, Severity } from "../types";

interface DeviceDetailPayload {
  device: DeviceItem;
  vulnerabilities: Array<{ id: number; name: string; severity: Severity; affected_target?: string; detected_at: string }>;
  alerts: Array<{ id: number; title: string; severity: Severity; is_resolved: boolean; detected_at: string }>;
}

export const DevicesPage: React.FC = () => {
  const [devices, setDevices] = useState<DeviceItem[]>([]);
  const [filter, setFilter] = useState<string>("all");
  const [selected, setSelected] = useState<DeviceDetailPayload | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  const loadDevices = async () => {
    setLoading(true);
    try {
      const res = await api.get<DeviceItem[]>("/api/devices");
      setDevices(res.data);
    } catch (err) {
      setError(getApiErrorMessage(err, "Failed to load connected devices."));
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadDevices();
  }, []);

  const updateTrust = async (deviceId: number, trustStatus: "trusted" | "unfamiliar" | "flagged") => {
    try {
      const res = await api.patch<DeviceItem>(`/api/devices/${deviceId}`, { trust_status: trustStatus });
      setDevices((prev) => prev.map((d) => (d.id === deviceId ? res.data : d)));
    } catch (err) {
      setError(getApiErrorMessage(err, "Failed to update device trust status."));
    }
  };

  const removeTrust = async (deviceId: number) => {
    try {
      const res = await api.delete<DeviceItem>(`/api/devices/${deviceId}/trust`);
      setDevices((prev) => prev.map((d) => (d.id === deviceId ? res.data : d)));
    } catch (err) {
      setError(getApiErrorMessage(err, "Failed to remove trust status."));
    }
  };

  const viewDetails = async (deviceId: number) => {
    try {
      const res = await api.get<DeviceDetailPayload>(`/api/devices/${deviceId}`);
      setSelected(res.data);
    } catch (err) {
      setError(getApiErrorMessage(err, "Failed to load device details."));
    }
  };

  const filtered = filter === "all" ? devices : devices.filter((d) => d.trust_status === filter);

  return (
    <div className="space-y-6">
      <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-3">
        <div>
          <h1 className="text-2xl font-bold text-white">Connected Devices</h1>
          <p className="text-xs text-slate-400">
            Unfamiliar devices require owner verification and are never automatically labeled malicious
          </p>
        </div>
        <div className="flex gap-2 text-xs">
          {["all", "trusted", "unfamiliar", "flagged"].map((tab) => (
            <button
              key={tab}
              onClick={() => setFilter(tab)}
              className={`px-3 py-1.5 rounded-xl capitalize border transition ${
                filter === tab
                  ? "bg-cyan-500/20 text-cyan-200 border-cyan-400/40"
                  : "bg-slate-900 text-slate-400 border-slate-800 hover:text-white"
              }`}
            >
              {tab}
            </button>
          ))}
        </div>
      </div>

      {error && (
        <div className="p-3 rounded-xl bg-rose-500/15 border border-rose-500/40 text-xs text-rose-200">
          {error}
        </div>
      )}

      <GlassCard>
        <div className="overflow-x-auto">
          <table className="w-full text-left text-xs">
            <thead>
              <tr className="border-b border-slate-800 text-slate-400 font-mono">
                <th className="py-2.5 pr-4">Device</th>
                <th className="py-2.5 pr-4">IP / MAC</th>
                <th className="py-2.5 pr-4">Vendor</th>
                <th className="py-2.5 pr-4">First / Last Seen</th>
                <th className="py-2.5 pr-4">Trust</th>
                <th className="py-2.5 text-right">Actions</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-800/70">
              {loading ? (
                <tr>
                  <td colSpan={6} className="py-8 text-center text-slate-400">
                    Loading devices...
                  </td>
                </tr>
              ) : filtered.length === 0 ? (
                <tr>
                  <td colSpan={6} className="py-8 text-center text-slate-400">
                    No matching devices found.
                  </td>
                </tr>
              ) : (
                filtered.map((dev) => (
                  <tr key={dev.id} className="hover:bg-slate-900/40">
                    <td className="py-3 pr-4">
                      <button
                        onClick={() => viewDetails(dev.id)}
                        className="flex items-center gap-2 text-left font-medium text-white hover:text-cyan-300"
                      >
                        <Laptop className="w-4 h-4 text-cyan-400 shrink-0" />
                        <span>{dev.custom_name || dev.hostname || dev.ip_address}</span>
                      </button>
                    </td>
                    <td className="py-3 pr-4 font-mono">
                      <div className="text-cyan-300">{dev.ip_address}</div>
                      <div className="text-[11px] text-slate-400">{dev.mac_address || "Unavailable"}</div>
                    </td>
                    <td className="py-3 pr-4 text-slate-300">{dev.vendor || "Unknown"}</td>
                    <td className="py-3 pr-4 text-[11px] text-slate-400">
                      <div>First: {new Date(dev.first_detected_at).toLocaleDateString()}</div>
                      <div>Last: {new Date(dev.last_seen_at).toLocaleTimeString()}</div>
                    </td>
                    <td className="py-3 pr-4">
                      <span
                        className={`px-2.5 py-0.5 rounded-full text-[11px] font-mono border ${
                          dev.trust_status === "trusted"
                            ? "bg-emerald-500/15 text-emerald-300 border-emerald-500/30"
                            : dev.trust_status === "flagged"
                            ? "bg-rose-500/15 text-rose-300 border-rose-500/30"
                            : "bg-amber-500/15 text-amber-300 border-amber-500/30"
                        }`}
                      >
                        {dev.trust_status}
                      </span>
                    </td>
                    <td className="py-3 text-right space-x-1.5 whitespace-nowrap">
                      {dev.trust_status !== "trusted" ? (
                        <button
                          onClick={() => updateTrust(dev.id, "trusted")}
                          className="inline-flex items-center gap-1 px-2.5 py-1 rounded-lg bg-emerald-500/15 text-emerald-300 hover:bg-emerald-500/25"
                        >
                          <ShieldCheck className="w-3.5 h-3.5" /> Trust
                        </button>
                      ) : (
                        <button
                          onClick={() => removeTrust(dev.id)}
                          className="inline-flex items-center gap-1 px-2.5 py-1 rounded-lg bg-slate-800 text-slate-300 hover:bg-slate-700"
                        >
                          <ShieldOff className="w-3.5 h-3.5" /> Untrust
                        </button>
                      )}
                      {dev.trust_status !== "flagged" && (
                        <button
                          onClick={() => updateTrust(dev.id, "flagged")}
                          className="inline-flex items-center gap-1 px-2.5 py-1 rounded-lg bg-rose-500/15 text-rose-300 hover:bg-rose-500/25"
                        >
                          <Flag className="w-3.5 h-3.5" /> Flag
                        </button>
                      )}
                    </td>
                  </tr>
                ))
              )}
            </tbody>
          </table>
        </div>
      </GlassCard>

      {/* Device Details Modal */}
      {selected && (
        <div className="fixed inset-0 z-50 bg-black/70 flex items-center justify-center p-4">
          <div className="w-full max-w-xl glass-panel rounded-2xl p-6 space-y-4 border border-cyan-500/30">
            <div className="flex items-center justify-between">
              <h3 className="text-lg font-semibold text-white">
                {selected.device.custom_name || selected.device.hostname || selected.device.ip_address}
              </h3>
              <button onClick={() => setSelected(null)} className="text-slate-400 hover:text-white">
                <X className="w-5 h-5" />
              </button>
            </div>
            <div className="grid grid-cols-2 gap-3 text-xs bg-slate-900/70 p-3 rounded-xl">
              <div>IP: <span className="font-mono text-cyan-300">{selected.device.ip_address}</span></div>
              <div>MAC: <span className="font-mono text-slate-200">{selected.device.mac_address || "N/A"}</span></div>
              <div>Vendor: <span className="text-slate-200">{selected.device.vendor || "Unknown"}</span></div>
              <div>Open Ports: <span className="font-mono text-slate-200">{selected.device.open_ports.join(", ") || "None"}</span></div>
            </div>
            <div>
              <h4 className="text-xs font-semibold text-slate-300 mb-2">
                Associated Vulnerabilities ({selected.vulnerabilities.length})
              </h4>
              {selected.vulnerabilities.length === 0 ? (
                <p className="text-xs text-slate-400">No vulnerabilities recorded for this device.</p>
              ) : (
                <div className="space-y-1.5 max-h-40 overflow-y-auto">
                  {selected.vulnerabilities.map((v) => (
                    <div key={v.id} className="flex items-center justify-between text-xs p-2 rounded-lg bg-slate-900">
                      <span>{v.name}</span>
                      <SeverityBadge severity={v.severity} />
                    </div>
                  ))}
                </div>
              )}
            </div>
          </div>
        </div>
      )}
    </div>
  );
};
