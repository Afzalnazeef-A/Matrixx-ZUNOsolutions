import React, { useState } from "react";
import { BellRing, Check, CheckCheck, ShieldCheck } from "lucide-react";
import { GlassCard } from "../components/GlassCard";
import { SeverityBadge } from "../components/SeverityBadge";
import { useAlerts } from "../context/AlertContext";
import { AlertItem } from "../types";

export const AlertsPage: React.FC = () => {
  const { alerts, markAsRead, resolveAlert, markAllRead } = useAlerts();
  const [severityFilter, setSeverityFilter] = useState<string>("ALL");
  const [selectedAlert, setSelectedAlert] = useState<AlertItem | null>(null);

  const filtered =
    severityFilter === "ALL" ? alerts : alerts.filter((a) => a.severity === severityFilter);

  return (
    <div className="space-y-6">
      <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-3">
        <div>
          <h1 className="text-2xl font-bold text-white">Real-Time Warning Agent</h1>
          <p className="text-xs text-slate-400">
            WebSocket-delivered alerts, severity filtering, and remediation tracking
          </p>
        </div>
        <button
          onClick={() => markAllRead()}
          className="inline-flex items-center gap-2 px-4 py-2 rounded-xl bg-slate-900 border border-cyan-500/25 text-xs text-cyan-300 hover:bg-slate-800"
        >
          <CheckCheck className="w-4 h-4" /> Mark All Read
        </button>
      </div>

      <div className="flex flex-wrap gap-2 text-xs">
        {["ALL", "CRITICAL", "HIGH", "MEDIUM", "LOW", "INFORMATIONAL"].map((sev) => (
          <button
            key={sev}
            onClick={() => setSeverityFilter(sev)}
            className={`px-3 py-1.5 rounded-xl border transition ${
              severityFilter === sev
                ? "bg-cyan-500/20 text-cyan-200 border-cyan-400/40"
                : "bg-slate-900 text-slate-400 border-slate-800 hover:text-white"
            }`}
          >
            {sev}
          </button>
        ))}
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        <GlassCard className="lg:col-span-2 space-y-3">
          {filtered.length === 0 ? (
            <div className="py-10 text-center text-xs text-slate-400">
              No alerts match the selected filter.
            </div>
          ) : (
            filtered.map((alert) => (
              <div
                key={alert.id}
                onClick={() => setSelectedAlert(alert)}
                className={`p-3.5 rounded-xl border cursor-pointer transition ${
                  selectedAlert?.id === alert.id
                    ? "bg-cyan-500/10 border-cyan-400/40"
                    : alert.is_resolved
                    ? "bg-slate-900/40 border-slate-800/60 opacity-65"
                    : "bg-slate-900/80 border-slate-800 hover:border-cyan-500/30"
                }`}
              >
                <div className="flex flex-wrap items-center justify-between gap-2 mb-1.5">
                  <div className="flex items-center gap-2">
                    <SeverityBadge severity={alert.severity} />
                    <span className="text-[11px] font-mono text-fuchsia-300">{alert.category}</span>
                    {!alert.is_read && (
                      <span className="w-2 h-2 rounded-full bg-cyan-400" title="Unread" />
                    )}
                  </div>
                  <span className="text-[11px] font-mono text-slate-400">
                    {new Date(alert.detected_at).toLocaleString()}
                  </span>
                </div>
                <p className="text-sm font-semibold text-white">{alert.title}</p>
                <p className="text-xs text-slate-400 mt-0.5 line-clamp-1">{alert.possible_risk}</p>
              </div>
            ))
          )}
        </GlassCard>

        <GlassCard className="space-y-4 h-fit">
          <div className="flex items-center gap-2 text-sm font-semibold text-white">
            <BellRing className="w-4 h-4 text-cyan-400" />
            <span>Alert Details</span>
          </div>
          {!selectedAlert ? (
            <p className="text-xs text-slate-400">Select an alert from the list to inspect full evidence and remediation.</p>
          ) : (
            <div className="space-y-3 text-xs">
              <div className="flex items-center gap-2">
                <SeverityBadge severity={selectedAlert.severity} />
                <span className="font-mono text-slate-300">{selectedAlert.category}</span>
              </div>
              <h3 className="text-sm font-semibold text-white">{selectedAlert.title}</h3>
              {selectedAlert.affected_target && (
                <div>
                  <span className="text-slate-400">Affected Target: </span>
                  <span className="font-mono text-cyan-300">{selectedAlert.affected_target}</span>
                </div>
              )}
              <div className="p-2.5 rounded-lg bg-slate-900 border border-slate-800">
                <span className="text-slate-400 block mb-1">Possible Risk</span>
                <p className="text-slate-200">{selectedAlert.possible_risk}</p>
              </div>
              <div className="p-2.5 rounded-lg bg-slate-900 border border-slate-800">
                <span className="text-slate-400 block mb-1">Recommended Remediation</span>
                <p className="text-emerald-300">{selectedAlert.recommended_remediation}</p>
              </div>
              {selectedAlert.evidence && (
                <div className="p-2.5 rounded-lg bg-slate-900 border border-slate-800">
                  <span className="text-slate-400 block mb-1">Evidence</span>
                  <p className="font-mono text-[11px] text-cyan-300/90">{selectedAlert.evidence}</p>
                </div>
              )}
              <div className="flex gap-2 pt-2">
                {!selectedAlert.is_read && (
                  <button
                    onClick={() => markAsRead(selectedAlert.id)}
                    className="flex-1 inline-flex items-center justify-center gap-1 py-2 rounded-xl bg-slate-800 hover:bg-slate-700 text-slate-200"
                  >
                    <Check className="w-3.5 h-3.5" /> Mark Read
                  </button>
                )}
                {!selectedAlert.is_resolved && (
                  <button
                    onClick={() => resolveAlert(selectedAlert.id)}
                    className="flex-1 inline-flex items-center justify-center gap-1 py-2 rounded-xl bg-emerald-500/20 hover:bg-emerald-500/30 text-emerald-300 border border-emerald-500/30"
                  >
                    <ShieldCheck className="w-3.5 h-3.5" /> Resolve
                  </button>
                )}
              </div>
            </div>
          )}
        </GlassCard>
      </div>
    </div>
  );
};
