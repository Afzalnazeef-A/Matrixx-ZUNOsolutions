import React, { useState } from "react";
import { Bell, CheckCheck, ExternalLink } from "lucide-react";
import { Link } from "react-router-dom";
import { useAlerts } from "../context/AlertContext";
import { SeverityBadge } from "./SeverityBadge";

export const NotificationCenter: React.FC = () => {
  const { alerts, unreadCount, markAsRead, markAllRead } = useAlerts();
  const [open, setOpen] = useState(false);

  return (
    <div className="relative">
      <button
        onClick={() => setOpen((v) => !v)}
        className="relative p-2.5 rounded-xl bg-slate-900/80 border border-cyan-500/20 hover:border-cyan-400/50 text-slate-200 transition"
        aria-label="Open notification center"
      >
        <Bell className="w-5 h-5 text-cyan-300" />
        {unreadCount > 0 && (
          <span className="absolute -top-1 -right-1 min-w-[18px] h-[18px] px-1 rounded-full bg-fuchsia-500 text-[10px] font-bold text-white flex items-center justify-center shadow-[0_0_10px_rgba(236,72,153,0.7)]">
            {unreadCount > 99 ? "99+" : unreadCount}
          </span>
        )}
      </button>

      {open && (
        <div className="absolute right-0 mt-2 w-80 sm:w-96 glass-panel rounded-2xl p-4 z-50 border border-cyan-500/30 shadow-2xl">
          <div className="flex items-center justify-between pb-3 border-b border-slate-800">
            <div>
              <h3 className="text-sm font-semibold text-white">Real-Time Warning Center</h3>
              <p className="text-xs text-slate-400">{unreadCount} unread security alert(s)</p>
            </div>
            <button
              onClick={() => markAllRead()}
              className="inline-flex items-center gap-1 text-xs text-cyan-300 hover:text-cyan-200"
            >
              <CheckCheck className="w-3.5 h-3.5" /> Mark all read
            </button>
          </div>

          <div className="max-h-80 overflow-y-auto divide-y divide-slate-800/80 my-2">
            {alerts.length === 0 ? (
              <p className="py-6 text-center text-xs text-slate-400">No alerts recorded yet.</p>
            ) : (
              alerts.slice(0, 8).map((alert) => (
                <div
                  key={alert.id}
                  onClick={() => !alert.is_read && markAsRead(alert.id)}
                  className={`py-2.5 px-2 rounded-lg cursor-pointer transition ${
                    alert.is_read ? "opacity-65" : "bg-cyan-500/5 hover:bg-cyan-500/10"
                  }`}
                >
                  <div className="flex items-center justify-between gap-2 mb-1">
                    <SeverityBadge severity={alert.severity} />
                    <span className="text-[10px] font-mono text-slate-400">
                      {new Date(alert.detected_at).toLocaleTimeString()}
                    </span>
                  </div>
                  <p className="text-xs font-medium text-slate-100 line-clamp-1">{alert.title}</p>
                  <p className="text-[11px] text-slate-400 line-clamp-1">{alert.category}</p>
                </div>
              ))
            )}
          </div>

          <Link
            to="/alerts"
            onClick={() => setOpen(false)}
            className="mt-2 w-full inline-flex items-center justify-center gap-1.5 py-2 rounded-xl bg-cyan-500/10 hover:bg-cyan-500/20 text-cyan-300 text-xs font-medium border border-cyan-500/20 transition"
          >
            View All Alerts <ExternalLink className="w-3.5 h-3.5" />
          </Link>
        </div>
      )}
    </div>
  );
};
