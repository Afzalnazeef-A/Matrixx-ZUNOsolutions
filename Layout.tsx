import React, { useState } from "react";
import { NavLink, Outlet, useNavigate } from "react-router-dom";
import {
  Activity,
  BellRing,
  Bot,
  FileText,
  Laptop,
  LayoutDashboard,
  LogOut,
  Menu,
  Radar,
  Settings,
  ShieldAlert,
  Wifi,
  X,
} from "lucide-react";
import { useAlerts } from "../context/AlertContext";
import { useAuth } from "../context/AuthContext";
import { MatrixxLogo } from "./MatrixxLogo";
import { NotificationCenter } from "./NotificationCenter";
import { SeverityBadge } from "./SeverityBadge";

const NAV_ITEMS = [
  { to: "/", label: "Dashboard", icon: LayoutDashboard },
  { to: "/scanner", label: "Network Scanner", icon: Radar },
  { to: "/devices", label: "Connected Devices", icon: Laptop },
  { to: "/vulnerabilities", label: "Wi-Fi Vulnerabilities", icon: ShieldAlert },
  { to: "/threats", label: "Threat Engine", icon: Activity },
  { to: "/alerts", label: "Real-Time Alerts", icon: BellRing },
  { to: "/assistant", label: "MATRIXX AI", icon: Bot },
  { to: "/reports", label: "Security Reports", icon: FileText },
  { to: "/settings", label: "Settings", icon: Settings },
];

export const Layout: React.FC = () => {
  const { user, logout } = useAuth();
  const { wsConnected, latestToast, dismissToast } = useAlerts();
  const [mobileOpen, setMobileOpen] = useState(false);
  const navigate = useNavigate();

  const handleLogout = () => {
    logout();
    navigate("/login");
  };

  return (
    <div className="min-h-screen bg-[#040711] cyber-grid-bg text-slate-100 flex">
      {/* Desktop Sidebar */}
      <aside className="hidden lg:flex lg:w-64 lg:flex-col lg:fixed lg:inset-y-0 bg-[#070C1A]/95 backdrop-blur-xl border-r border-cyan-500/15 z-30">
        <div className="p-5 border-b border-slate-800/80">
          <MatrixxLogo />
        </div>
        <nav className="flex-1 p-3 space-y-1 overflow-y-auto">
          {NAV_ITEMS.map((item) => {
            const Icon = item.icon;
            return (
              <NavLink
                key={item.to}
                to={item.to}
                end={item.to === "/"}
                className={({ isActive }) =>
                  `flex items-center gap-3 px-3.5 py-2.5 rounded-xl text-sm font-medium transition-all ${
                    isActive
                      ? "bg-gradient-to-r from-cyan-500/20 via-blue-500/15 to-fuchsia-500/10 text-cyan-300 border border-cyan-400/30 shadow-[0_0_16px_rgba(34,211,238,0.12)]"
                      : "text-slate-400 hover:text-slate-100 hover:bg-slate-800/50"
                  }`
                }
              >
                <Icon className="w-4 h-4 shrink-0" />
                <span>{item.label}</span>
              </NavLink>
            );
          })}
        </nav>
        <div className="p-4 border-t border-slate-800/80 space-y-3">
          <div className="flex items-center justify-between px-2 py-1.5 rounded-lg bg-slate-900/80 border border-slate-800">
            <span className="text-xs text-slate-400">Live Agent</span>
            <span
              className={`inline-flex items-center gap-1.5 text-xs font-mono ${
                wsConnected ? "text-emerald-400" : "text-amber-400"
              }`}
            >
              <span
                className={`w-2 h-2 rounded-full ${
                  wsConnected ? "bg-emerald-400 animate-pulse" : "bg-amber-400"
                }`}
              />
              {wsConnected ? "ONLINE" : "RECONNECT"}
            </span>
          </div>
          <button
            onClick={handleLogout}
            className="w-full flex items-center justify-center gap-2 px-3 py-2 rounded-xl text-xs font-medium text-rose-300 bg-rose-500/10 hover:bg-rose-500/20 border border-rose-500/20 transition"
          >
            <LogOut className="w-4 h-4" /> Sign Out
          </button>
        </div>
      </aside>

      {/* Mobile Drawer */}
      {mobileOpen && (
        <div className="fixed inset-0 z-50 lg:hidden flex">
          <div className="fixed inset-0 bg-black/70" onClick={() => setMobileOpen(false)} />
          <aside className="relative w-72 bg-[#070C1A] border-r border-cyan-500/20 p-4 flex flex-col z-10">
            <div className="flex items-center justify-between mb-6">
              <MatrixxLogo size={30} />
              <button onClick={() => setMobileOpen(false)} className="p-1.5 text-slate-400">
                <X className="w-5 h-5" />
              </button>
            </div>
            <nav className="flex-1 space-y-1">
              {NAV_ITEMS.map((item) => {
                const Icon = item.icon;
                return (
                  <NavLink
                    key={item.to}
                    to={item.to}
                    end={item.to === "/"}
                    onClick={() => setMobileOpen(false)}
                    className={({ isActive }) =>
                      `flex items-center gap-3 px-3.5 py-2.5 rounded-xl text-sm font-medium ${
                        isActive
                          ? "bg-cyan-500/20 text-cyan-300 border border-cyan-400/30"
                          : "text-slate-400 hover:text-white"
                      }`
                    }
                  >
                    <Icon className="w-4 h-4" />
                    <span>{item.label}</span>
                  </NavLink>
                );
              })}
            </nav>
            <button
              onClick={handleLogout}
              className="mt-4 flex items-center justify-center gap-2 px-3 py-2.5 rounded-xl text-xs font-medium text-rose-300 bg-rose-500/10 border border-rose-500/20"
            >
              <LogOut className="w-4 h-4" /> Sign Out
            </button>
          </aside>
        </div>
      )}

      {/* Main Content */}
      <div className="flex-1 lg:pl-64 flex flex-col min-w-0">
        <header className="sticky top-0 z-20 h-16 bg-[#060B18]/85 backdrop-blur-xl border-b border-cyan-500/15 px-4 sm:px-6 flex items-center justify-between">
          <div className="flex items-center gap-3">
            <button
              onClick={() => setMobileOpen(true)}
              className="lg:hidden p-2 rounded-lg bg-slate-900 border border-slate-800 text-slate-300"
              aria-label="Open navigation menu"
            >
              <Menu className="w-5 h-5" />
            </button>
            <div className="hidden sm:flex items-center gap-2 text-xs font-mono text-cyan-300/80 bg-cyan-500/10 px-3 py-1.5 rounded-full border border-cyan-500/20">
              <Wifi className="w-3.5 h-3.5" />
              <span>Authorized Local Security Console</span>
            </div>
          </div>

          <div className="flex items-center gap-3">
            <NotificationCenter />
            <div className="hidden sm:flex flex-col text-right">
              <span className="text-xs font-semibold text-slate-200">{user?.full_name}</span>
              <span className="text-[11px] font-mono text-slate-400">{user?.email}</span>
            </div>
          </div>
        </header>

        <main className="flex-1 p-4 sm:p-6 lg:p-8 max-w-7xl w-full mx-auto">
          <Outlet />
        </main>
      </div>

      {/* Real-time WebSocket Toast */}
      {latestToast && (
        <div className="fixed bottom-5 right-5 z-50 max-w-sm glass-panel rounded-2xl p-4 border border-fuchsia-500/40 shadow-[0_0_30px_rgba(236,72,153,0.2)]">
          <div className="flex items-start justify-between gap-3">
            <div className="space-y-1">
              <div className="flex items-center gap-2">
                <SeverityBadge severity={latestToast.severity} />
                <span className="text-[11px] font-mono text-fuchsia-300">{latestToast.category}</span>
              </div>
              <p className="text-sm font-semibold text-white">{latestToast.title}</p>
              <p className="text-xs text-slate-300 line-clamp-2">{latestToast.possible_risk}</p>
            </div>
            <button
              onClick={dismissToast}
              className="text-slate-400 hover:text-white p-1"
              aria-label="Dismiss alert notification"
            >
              <X className="w-4 h-4" />
            </button>
          </div>
        </div>
      )}
    </div>
  );
};
