import React from "react";
import { Severity } from "../types";

const SEVERITY_STYLES: Record<Severity, string> = {
  CRITICAL: "bg-rose-500/15 text-rose-300 border-rose-500/40",
  HIGH: "bg-orange-500/15 text-orange-300 border-orange-500/40",
  MEDIUM: "bg-amber-500/15 text-amber-300 border-amber-500/40",
  LOW: "bg-cyan-500/15 text-cyan-300 border-cyan-500/40",
  INFORMATIONAL: "bg-slate-500/20 text-slate-300 border-slate-500/40",
};

export const SeverityBadge: React.FC<{ severity: Severity }> = ({ severity }) => {
  const style = SEVERITY_STYLES[severity] || SEVERITY_STYLES.INFORMATIONAL;
  return (
    <span
      className={`inline-flex items-center px-2.5 py-0.5 rounded-full text-[11px] font-mono font-semibold border ${style}`}
    >
      {severity}
    </span>
  );
};
