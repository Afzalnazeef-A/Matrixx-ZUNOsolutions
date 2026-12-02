import React, { useEffect, useState } from "react";
import { CheckCircle, Play, ShieldAlert } from "lucide-react";
import { GlassCard } from "../components/GlassCard";
import { SeverityBadge } from "../components/SeverityBadge";
import { api, getApiErrorMessage } from "../services/api";
import { VulnerabilityItem } from "../types";

export const VulnerabilitiesPage: React.FC = () => {
  const [vulns, setVulns] = useState<VulnerabilityItem[]>([]);
  const [severityFilter, setSeverityFilter] = useState<string>("ALL");
  const [passwordHint, setPasswordHint] = useState<string>("");
  const [scanning, setScanning] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const loadVulns = async () => {
    try {
      const res = await api.get<VulnerabilityItem[]>("/api/vulnerabilities");
      setVulns(res.data);
    } catch (err) {
      setError(getApiErrorMessage(err, "Failed to load vulnerability findings."));
    }
  };

  useEffect(() => {
    loadVulns();
  }, []);

  const handleScan = async () => {
    setScanning(true);
    setError(null);
    try {
      await api.post("/api/vulnerabilities/scan", {
        provided_password_strength: passwordHint || undefined,
      });
      await loadVulns();
    } catch (err) {
      setError(getApiErrorMessage(err, "Vulnerability scan failed."));
    } finally {
      setScanning(false);
    }
  };

  const toggleResolve = async (id: number) => {
    try {
      const res = await api.patch<VulnerabilityItem>(`/api/vulnerabilities/${id}/resolve`);
      setVulns((prev) => prev.map((v) => (v.id === id ? res.data : v)));
    } catch (err) {
      setError(getApiErrorMessage(err, "Failed to update vulnerability status."));
    }
  };

  const filtered =
    severityFilter === "ALL" ? vulns : vulns.filter((v) => v.severity === severityFilter);

  return (
    <div className="space-y-6">
      <div className="flex flex-col md:flex-row md:items-center md:justify-between gap-4">
        <div>
          <h1 className="text-2xl font-bold text-white">Wi-Fi Vulnerability Scanner</h1>
          <p className="text-xs text-slate-400">
            Evidence-based checks for encryption, router exposure, and unnecessary open ports
          </p>
        </div>
        <div className="flex flex-wrap items-center gap-2">
          <select
            value={passwordHint}
            onChange={(e) => setPasswordHint(e.target.value)}
            className="px-3 py-2 rounded-xl bg-slate-900 border border-slate-700 text-xs text-slate-200"
          >
            <option value="">Passphrase check: Not provided</option>
            <option value="weak">Passphrase indicator: Weak / Default</option>
            <option value="strong">Passphrase indicator: Strong (14+ chars)</option>
          </select>
          <button
            onClick={handleScan}
            disabled={scanning}
            className="inline-flex items-center gap-2 px-4 py-2 rounded-xl text-xs font-semibold text-slate-950 bg-gradient-to-r from-cyan-400 to-blue-400 hover:opacity-90 disabled:opacity-50"
          >
            <Play className="w-3.5 h-3.5" />
            {scanning ? "Auditing..." : "Run Vulnerability Audit"}
          </button>
        </div>
      </div>

      {error && (
        <div className="p-3 rounded-xl bg-rose-500/15 border border-rose-500/40 text-xs text-rose-200">
          {error}
        </div>
      )}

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

      <div className="space-y-4">
        {filtered.length === 0 ? (
          <GlassCard>
            <p className="text-sm text-slate-400 text-center py-6">
              No vulnerability findings match this filter. Run an audit to inspect your network.
            </p>
          </GlassCard>
        ) : (
          filtered.map((v) => (
            <GlassCard key={v.id} className={v.is_resolved ? "opacity-60" : ""}>
              <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-2 mb-3">
                <div className="flex flex-wrap items-center gap-2">
                  <SeverityBadge severity={v.severity} />
                  <span
                    className={`px-2 py-0.5 rounded-md text-[11px] font-mono ${
                      v.check_status === "incomplete"
                        ? "bg-amber-500/15 text-amber-300"
                        : "bg-blue-500/15 text-blue-300"
                    }`}
                  >
                    {v.check_status === "incomplete" ? "CHECK INCOMPLETE" : "EVIDENCE VERIFIED"}
                  </span>
                  <h3 className="text-sm font-semibold text-white flex items-center gap-1.5">
                    <ShieldAlert className="w-4 h-4 text-cyan-400" />
                    {v.name}
                  </h3>
                </div>
                <button
                  onClick={() => toggleResolve(v.id)}
                  className="inline-flex items-center gap-1.5 px-3 py-1 rounded-lg bg-slate-900 border border-slate-700 text-xs text-slate-200 hover:border-cyan-400"
                >
                  <CheckCircle className="w-3.5 h-3.5 text-emerald-400" />
                  {v.is_resolved ? "Reopen" : "Mark Resolved"}
                </button>
              </div>

              <div className="grid grid-cols-1 md:grid-cols-2 gap-3 text-xs">
                <div className="p-3 rounded-xl bg-slate-900/70 border border-slate-800 space-y-1">
                  <span className="text-slate-400 font-semibold block">Description & Evidence</span>
                  <p className="text-slate-200">{v.description}</p>
                  <p className="font-mono text-[11px] text-cyan-300/90 pt-1">{v.evidence}</p>
                </div>
                <div className="p-3 rounded-xl bg-slate-900/70 border border-slate-800 space-y-1">
                  <span className="text-slate-400 font-semibold block">Potential Impact & Remediation</span>
                  <p className="text-slate-300">{v.potential_impact}</p>
                  <p className="text-emerald-300 pt-1">
                    <b>Recommended Solution:</b> {v.recommended_solution}
                  </p>
                </div>
              </div>
            </GlassCard>
          ))
        )}
      </div>
    </div>
  );
};
