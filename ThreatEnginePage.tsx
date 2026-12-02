import React, { useEffect, useState } from "react";
import { Activity, Cpu, Play, Sliders } from "lucide-react";
import { GlassCard } from "../components/GlassCard";
import { SeverityBadge } from "../components/SeverityBadge";
import { api, getApiErrorMessage } from "../services/api";
import { ThreatItem, ThreatRuleItem } from "../types";

export const ThreatEnginePage: React.FC = () => {
  const [threats, setThreats] = useState<ThreatItem[]>([]);
  const [rules, setRules] = useState<ThreatRuleItem[]>([]);
  const [telemetryNote, setTelemetryNote] = useState<string | null>(null);
  const [analyzing, setAnalyzing] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const loadData = async () => {
    try {
      const [tRes, rRes] = await Promise.all([
        api.get<ThreatItem[]>("/api/threats"),
        api.get<ThreatRuleItem[]>("/api/threats/rules"),
      ]);
      setThreats(tRes.data);
      setRules(rRes.data);
    } catch (err) {
      setError(getApiErrorMessage(err, "Failed to load threat engine data."));
    }
  };

  useEffect(() => {
    loadData();
  }, []);

  const handleAnalyze = async () => {
    setAnalyzing(true);
    setError(null);
    try {
      const res = await api.post("/api/threats/analyze");
      setTelemetryNote(res.data.telemetry?.limitation_note || null);
      await loadData();
    } catch (err) {
      setError(getApiErrorMessage(err, "Threat analysis failed."));
    } finally {
      setAnalyzing(false);
    }
  };

  const toggleRule = async (rule: ThreatRuleItem) => {
    try {
      const res = await api.patch<ThreatRuleItem>(`/api/threats/rules/${rule.id}`, {
        enabled: !rule.enabled,
      });
      setRules((prev) => prev.map((r) => (r.id === rule.id ? res.data : r)));
    } catch (err) {
      setError(getApiErrorMessage(err, "Failed to update detection rule."));
    }
  };

  const updateThreatStatus = async (id: number, status: "active" | "mitigated" | "dismissed") => {
    try {
      const res = await api.patch<ThreatItem>(`/api/threats/${id}`, { status });
      setThreats((prev) => prev.map((t) => (t.id === id ? res.data : t)));
    } catch (err) {
      setError(getApiErrorMessage(err, "Failed to update threat status."));
    }
  };

  return (
    <div className="space-y-6">
      <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-3">
        <div>
          <h1 className="text-2xl font-bold text-white">Threat Detection Engine</h1>
          <p className="text-xs text-slate-400">
            Scapy / PyShark packet inspection with OS network metadata fallback
          </p>
        </div>
        <button
          onClick={handleAnalyze}
          disabled={analyzing}
          className="inline-flex items-center gap-2 px-4 py-2 rounded-xl text-xs font-semibold text-slate-950 bg-gradient-to-r from-cyan-400 to-fuchsia-400 hover:opacity-90 disabled:opacity-50"
        >
          <Play className="w-3.5 h-3.5" />
          {analyzing ? "Analyzing Telemetry..." : "Run Live Threat Analysis"}
        </button>
      </div>

      {error && (
        <div className="p-3 rounded-xl bg-rose-500/15 border border-rose-500/40 text-xs text-rose-200">
          {error}
        </div>
      )}
      {telemetryNote && (
        <div className="p-3 rounded-xl bg-cyan-500/10 border border-cyan-500/30 text-xs text-cyan-200 flex items-center gap-2">
          <Cpu className="w-4 h-4 shrink-0" />
          <span>{telemetryNote}</span>
        </div>
      )}

      {/* Configurable Rules */}
      <GlassCard>
        <div className="flex items-center gap-2 text-sm font-semibold text-white mb-4">
          <Sliders className="w-4 h-4 text-cyan-400" />
          <span>Configurable Detection Rules</span>
        </div>
        <div className="grid grid-cols-1 md:grid-cols-2 gap-3">
          {rules.map((rule) => (
            <div
              key={rule.id}
              className="p-3.5 rounded-xl bg-slate-900/70 border border-slate-800 flex items-start justify-between gap-3"
            >
              <div className="space-y-1">
                <div className="flex items-center gap-2">
                  <SeverityBadge severity={rule.severity} />
                  <span className="text-xs font-semibold text-white">{rule.name}</span>
                </div>
                <p className="text-[11px] text-slate-400">{rule.description}</p>
              </div>
              <button
                onClick={() => toggleRule(rule)}
                className={`px-3 py-1 rounded-lg text-[11px] font-mono border shrink-0 ${
                  rule.enabled
                    ? "bg-emerald-500/15 text-emerald-300 border-emerald-500/40"
                    : "bg-slate-800 text-slate-400 border-slate-700"
                }`}
              >
                {rule.enabled ? "ENABLED" : "DISABLED"}
              </button>
            </div>
          ))}
        </div>
      </GlassCard>

      {/* Detected Threats */}
      <GlassCard>
        <div className="flex items-center gap-2 text-sm font-semibold text-white mb-4">
          <Activity className="w-4 h-4 text-fuchsia-400" />
          <span>Threat Detections ({threats.length})</span>
        </div>
        {threats.length === 0 ? (
          <p className="text-xs text-slate-400 py-6 text-center">
            No threats detected. Run a network scan or live analysis to evaluate current telemetry.
          </p>
        ) : (
          <div className="space-y-3">
            {threats.map((t) => (
              <div key={t.id} className="p-4 rounded-xl bg-slate-900/75 border border-slate-800 space-y-2">
                <div className="flex flex-wrap items-center justify-between gap-2">
                  <div className="flex items-center gap-2">
                    <SeverityBadge severity={t.severity} />
                    <span className="text-sm font-semibold text-white">{t.title}</span>
                    <span className="text-[11px] font-mono text-slate-400">({t.detection_source})</span>
                  </div>
                  <div className="flex items-center gap-1.5 text-xs">
                    <span className="px-2 py-0.5 rounded bg-slate-800 font-mono text-slate-300">{t.status}</span>
                    {t.status === "active" && (
                      <>
                        <button
                          onClick={() => updateThreatStatus(t.id, "mitigated")}
                          className="px-2.5 py-1 rounded-lg bg-emerald-500/15 text-emerald-300 hover:bg-emerald-500/25"
                        >
                          Mitigate
                        </button>
                        <button
                          onClick={() => updateThreatStatus(t.id, "dismissed")}
                          className="px-2.5 py-1 rounded-lg bg-slate-800 text-slate-300 hover:bg-slate-700"
                        >
                          Dismiss
                        </button>
                      </>
                    )}
                  </div>
                </div>
                <p className="text-xs text-slate-300">{t.description}</p>
                <p className="text-[11px] font-mono text-cyan-300/90">Evidence: {t.evidence}</p>
                <p className="text-xs text-emerald-300">Recommended Action: {t.recommended_action}</p>
              </div>
            ))}
          </div>
        )}
      </GlassCard>
    </div>
  );
};
