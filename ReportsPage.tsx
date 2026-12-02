import React, { useEffect, useState } from "react";
import { Download, FileText, Plus } from "lucide-react";
import { GlassCard } from "../components/GlassCard";
import { api, getApiErrorMessage } from "../services/api";
import { SecurityReportItem } from "../types";

export const ReportsPage: React.FC = () => {
  const [reports, setReports] = useState<SecurityReportItem[]>([]);
  const [title, setTitle] = useState("");
  const [generating, setGenerating] = useState(false);
  const [selected, setSelected] = useState<SecurityReportItem | null>(null);
  const [error, setError] = useState<string | null>(null);

  const loadReports = async () => {
    try {
      const res = await api.get<SecurityReportItem[]>("/api/reports");
      setReports(res.data);
      if (res.data.length > 0 && !selected) setSelected(res.data[0]);
    } catch (err) {
      setError(getApiErrorMessage(err, "Failed to load security reports."));
    }
  };

  useEffect(() => {
    loadReports();
  }, []);

  const handleGenerate = async () => {
    setGenerating(true);
    setError(null);
    try {
      const res = await api.post<SecurityReportItem>("/api/reports/generate", {
        title: title.trim() || undefined,
      });
      setTitle("");
      setReports((prev) => [res.data, ...prev]);
      setSelected(res.data);
    } catch (err) {
      setError(getApiErrorMessage(err, "Failed to generate report."));
    } finally {
      setGenerating(false);
    }
  };

  const handleDownloadPdf = async (report: SecurityReportItem) => {
    try {
      const res = await api.get(`/api/reports/${report.id}/pdf`, { responseType: "blob" });
      const blob = new Blob([res.data], { type: "application/pdf" });
      const url = window.URL.createObjectURL(blob);
      const link = document.createElement("a");
      link.href = url;
      link.download = `${report.report_identifier}.pdf`;
      document.body.appendChild(link);
      link.click();
      link.remove();
      window.URL.revokeObjectURL(url);
    } catch (err) {
      setError(getApiErrorMessage(err, "Failed to export PDF."));
    }
  };

  return (
    <div className="space-y-6">
      <div className="flex flex-col md:flex-row md:items-center md:justify-between gap-3">
        <div>
          <h1 className="text-2xl font-bold text-white">Security Reports</h1>
          <p className="text-xs text-slate-400">
            Generate timestamped Wi-Fi security audits and export PDF reports
          </p>
        </div>
        <div className="flex gap-2">
          <input
            type="text"
            value={title}
            onChange={(e) => setTitle(e.target.value)}
            placeholder="Optional custom report title..."
            className="px-3 py-2 rounded-xl bg-slate-900 border border-slate-700 text-xs text-white"
          />
          <button
            onClick={handleGenerate}
            disabled={generating}
            className="inline-flex items-center gap-1.5 px-4 py-2 rounded-xl text-xs font-semibold text-slate-950 bg-gradient-to-r from-cyan-400 to-blue-400 disabled:opacity-50"
          >
            <Plus className="w-4 h-4" />
            {generating ? "Generating..." : "Generate Report"}
          </button>
        </div>
      </div>

      {error && (
        <div className="p-3 rounded-xl bg-rose-500/15 border border-rose-500/40 text-xs text-rose-200">
          {error}
        </div>
      )}

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        <GlassCard className="space-y-2.5">
          <h2 className="text-sm font-semibold text-white mb-2">Previous Reports ({reports.length})</h2>
          {reports.length === 0 ? (
            <p className="text-xs text-slate-400 py-4">No reports generated yet.</p>
          ) : (
            reports.map((r) => (
              <div
                key={r.id}
                onClick={() => setSelected(r)}
                className={`p-3 rounded-xl border cursor-pointer transition ${
                  selected?.id === r.id
                    ? "bg-cyan-500/10 border-cyan-400/40"
                    : "bg-slate-900/70 border-slate-800 hover:border-cyan-500/30"
                }`}
              >
                <div className="flex items-center justify-between text-[11px] font-mono text-cyan-300">
                  <span>{r.report_identifier}</span>
                  <span>{r.security_score}/100</span>
                </div>
                <p className="text-xs font-medium text-white mt-1 line-clamp-1">{r.title}</p>
                <p className="text-[11px] text-slate-400 mt-0.5">
                  {new Date(r.generated_at).toLocaleString()}
                </p>
              </div>
            ))
          )}
        </GlassCard>

        <GlassCard className="lg:col-span-2 space-y-4">
          {!selected ? (
            <div className="py-12 text-center text-xs text-slate-400">
              Select or generate a report to inspect its summary and export PDF.
            </div>
          ) : (
            <>
              <div className="flex flex-wrap items-center justify-between gap-3 pb-3 border-b border-slate-800">
                <div>
                  <div className="flex items-center gap-2 text-cyan-300 font-mono text-xs">
                    <FileText className="w-4 h-4" />
                    <span>{selected.report_identifier}</span>
                    {selected.scan_identifier && <span>• Scan: {selected.scan_identifier}</span>}
                  </div>
                  <h3 className="text-base font-semibold text-white mt-1">{selected.title}</h3>
                </div>
                <button
                  onClick={() => handleDownloadPdf(selected)}
                  className="inline-flex items-center gap-2 px-4 py-2 rounded-xl bg-fuchsia-500/20 hover:bg-fuchsia-500/30 text-fuchsia-200 border border-fuchsia-500/40 text-xs font-semibold"
                >
                  <Download className="w-4 h-4" /> Export PDF
                </button>
              </div>

              <div className="grid grid-cols-2 sm:grid-cols-4 gap-3 text-xs">
                <div className="p-3 rounded-xl bg-slate-900/70 border border-slate-800">
                  <span className="text-slate-400 block">Security Score</span>
                  <span className="text-lg font-bold font-mono text-cyan-300">
                    {selected.security_score}/100
                  </span>
                </div>
                <div className="p-3 rounded-xl bg-slate-900/70 border border-slate-800">
                  <span className="text-slate-400 block">Devices</span>
                  <span className="text-lg font-bold font-mono text-white">{selected.total_devices}</span>
                </div>
                <div className="p-3 rounded-xl bg-slate-900/70 border border-slate-800">
                  <span className="text-slate-400 block">Vulnerabilities</span>
                  <span className="text-lg font-bold font-mono text-amber-300">
                    {selected.total_vulnerabilities}
                  </span>
                </div>
                <div className="p-3 rounded-xl bg-slate-900/70 border border-slate-800">
                  <span className="text-slate-400 block">Active Threats</span>
                  <span className="text-lg font-bold font-mono text-rose-300">{selected.total_threats}</span>
                </div>
              </div>

              <div className="p-3 rounded-xl bg-slate-900/70 border border-slate-800 text-xs space-y-1">
                <span className="text-slate-400 font-semibold block">Network Snapshot</span>
                <p className="text-slate-200">
                  SSID: <span className="font-mono text-cyan-300">{selected.ssid || "Unavailable"}</span> •
                  Recorded Alerts: <span className="font-mono">{selected.total_alerts}</span>
                </p>
              </div>
            </>
          )}
        </GlassCard>
      </div>
    </div>
  );
};
