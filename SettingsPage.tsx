import React, { useEffect, useState } from "react";
import { Key, Save, Settings as SettingsIcon, ShieldCheck } from "lucide-react";
import { GlassCard } from "../components/GlassCard";
import { useAuth } from "../context/AuthContext";
import { api, getApiErrorMessage } from "../services/api";
import { DeviceItem, Severity, UserSettings } from "../types";

export const SettingsPage: React.FC = () => {
  const { refreshUser } = useAuth();
  const [settings, setSettings] = useState<UserSettings | null>(null);
  const [trustedDevices, setTrustedDevices] = useState<DeviceItem[]>([]);
  const [currentPassword, setCurrentPassword] = useState("");
  const [newPassword, setNewPassword] = useState("");
  const [saving, setSaving] = useState(false);
  const [message, setMessage] = useState<string | null>(null);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    const load = async () => {
      try {
        const [sRes, dRes] = await Promise.all([
          api.get<UserSettings>("/api/settings"),
          api.get<DeviceItem[]>("/api/devices?trust_status=trusted"),
        ]);
        setSettings(sRes.data);
        setTrustedDevices(dRes.data);
      } catch (err) {
        setError(getApiErrorMessage(err, "Failed to load settings."));
      }
    };
    load();
  }, []);

  const handleSaveSettings = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!settings) return;
    setSaving(true);
    setMessage(null);
    setError(null);
    try {
      const res = await api.patch<UserSettings>("/api/settings", {
        full_name: settings.full_name,
        monitoring_enabled: settings.monitoring_enabled,
        scan_interval_seconds: settings.scan_interval_seconds,
        alert_min_severity: settings.alert_min_severity,
        email_notifications: settings.email_notifications,
        theme: settings.theme,
      });
      setSettings(res.data);
      await refreshUser();
      setMessage("Settings saved successfully.");
    } catch (err) {
      setError(getApiErrorMessage(err, "Failed to save settings."));
    } finally {
      setSaving(false);
    }
  };

  const handlePasswordChange = async (e: React.FormEvent) => {
    e.preventDefault();
    setMessage(null);
    setError(null);
    try {
      await api.post("/api/auth/change-password", {
        current_password: currentPassword,
        new_password: newPassword,
      });
      setCurrentPassword("");
      setNewPassword("");
      setMessage("Password changed successfully.");
    } catch (err) {
      setError(getApiErrorMessage(err, "Password change failed."));
    }
  };

  if (!settings) {
    return <div className="text-xs text-slate-400">Loading settings...</div>;
  }

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-white">Platform Settings</h1>
        <p className="text-xs text-slate-400">
          Profile, monitoring intervals, Gemini API status, and trusted device registry
        </p>
      </div>

      {message && (
        <div className="p-3 rounded-xl bg-emerald-500/15 border border-emerald-500/40 text-xs text-emerald-200">
          {message}
        </div>
      )}
      {error && (
        <div className="p-3 rounded-xl bg-rose-500/15 border border-rose-500/40 text-xs text-rose-200">
          {error}
        </div>
      )}

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <GlassCard>
          <form onSubmit={handleSaveSettings} className="space-y-4">
            <div className="flex items-center gap-2 text-sm font-semibold text-white">
              <SettingsIcon className="w-4 h-4 text-cyan-400" />
              <span>Profile & Monitoring Preferences</span>
            </div>

            <div>
              <label className="block text-xs text-slate-400 mb-1">Full Name</label>
              <input
                type="text"
                value={settings.full_name}
                onChange={(e) => setSettings({ ...settings, full_name: e.target.value })}
                className="w-full px-3 py-2 rounded-xl bg-slate-900 border border-slate-700 text-sm text-white"
              />
            </div>

            <div className="grid grid-cols-2 gap-3">
              <div>
                <label className="block text-xs text-slate-400 mb-1">Scan Interval (seconds)</label>
                <input
                  type="number"
                  min={30}
                  max={86400}
                  value={settings.scan_interval_seconds}
                  onChange={(e) =>
                    setSettings({ ...settings, scan_interval_seconds: Number(e.target.value) })
                  }
                  className="w-full px-3 py-2 rounded-xl bg-slate-900 border border-slate-700 text-sm text-white"
                />
              </div>

              <div>
                <label className="block text-xs text-slate-400 mb-1">Minimum Alert Severity</label>
                <select
                  value={settings.alert_min_severity}
                  onChange={(e) =>
                    setSettings({ ...settings, alert_min_severity: e.target.value as Severity })
                  }
                  className="w-full px-3 py-2 rounded-xl bg-slate-900 border border-slate-700 text-sm text-white"
                >
                  {["CRITICAL", "HIGH", "MEDIUM", "LOW", "INFORMATIONAL"].map((s) => (
                    <option key={s} value={s}>
                      {s}
                    </option>
                  ))}
                </select>
              </div>
            </div>

            <div>
              <label className="block text-xs text-slate-400 mb-1">Theme</label>
              <select
                value={settings.theme}
                onChange={(e) => setSettings({ ...settings, theme: e.target.value })}
                className="w-full px-3 py-2 rounded-xl bg-slate-900 border border-slate-700 text-sm text-white"
              >
                <option value="cyber-dark">Cyber Dark (Neon Cyan)</option>
                <option value="deep-navy">Deep Navy Enterprise</option>
                <option value="high-contrast">High Contrast SOC</option>
              </select>
            </div>

            <label className="flex items-center gap-2 text-xs text-slate-300 cursor-pointer">
              <input
                type="checkbox"
                checked={settings.monitoring_enabled}
                onChange={(e) => setSettings({ ...settings, monitoring_enabled: e.target.checked })}
                className="accent-cyan-400"
              />
              <span>Enable background monitoring agent</span>
            </label>

            <button
              type="submit"
              disabled={saving}
              className="inline-flex items-center gap-2 px-4 py-2 rounded-xl bg-gradient-to-r from-cyan-400 to-blue-400 text-slate-950 font-semibold text-xs"
            >
              <Save className="w-3.5 h-3.5" />
              {saving ? "Saving..." : "Save Preferences"}
            </button>
          </form>
        </GlassCard>

        <div className="space-y-6">
          <GlassCard>
            <div className="flex items-center justify-between mb-3">
              <span className="text-sm font-semibold text-white">Gemini AI Integration Status</span>
              <span
                className={`px-2.5 py-0.5 rounded-full text-[11px] font-mono border ${
                  settings.gemini_configured
                    ? "bg-emerald-500/15 text-emerald-300 border-emerald-500/30"
                    : "bg-amber-500/15 text-amber-300 border-amber-500/30"
                }`}
              >
                {settings.gemini_configured ? "CONNECTED" : "KEY NOT SET"}
              </span>
            </div>
            <p className="text-xs text-slate-400">
              Active Model: <span className="font-mono text-cyan-300">{settings.gemini_model}</span>.
              API keys are protected strictly in <code className="text-slate-200">backend/.env</code> and never exposed to the browser.
            </p>
          </GlassCard>

          <GlassCard>
            <form onSubmit={handlePasswordChange} className="space-y-3">
              <div className="flex items-center gap-2 text-sm font-semibold text-white">
                <Key className="w-4 h-4 text-fuchsia-400" />
                <span>Change Password</span>
              </div>
              <input
                type="password"
                required
                value={currentPassword}
                onChange={(e) => setCurrentPassword(e.target.value)}
                placeholder="Current password"
                className="w-full px-3 py-2 rounded-xl bg-slate-900 border border-slate-700 text-xs text-white"
              />
              <input
                type="password"
                required
                minLength={8}
                value={newPassword}
                onChange={(e) => setNewPassword(e.target.value)}
                placeholder="New password (min 8 chars)"
                className="w-full px-3 py-2 rounded-xl bg-slate-900 border border-slate-700 text-xs text-white"
              />
              <button
                type="submit"
                className="px-4 py-2 rounded-xl bg-slate-800 hover:bg-slate-700 text-xs text-white border border-slate-700"
              >
                Update Password
              </button>
            </form>
          </GlassCard>

          <GlassCard>
            <div className="flex items-center gap-2 text-sm font-semibold text-white mb-2">
              <ShieldCheck className="w-4 h-4 text-emerald-400" />
              <span>Trusted Devices ({trustedDevices.length})</span>
            </div>
            {trustedDevices.length === 0 ? (
              <p className="text-xs text-slate-400">No trusted devices marked yet.</p>
            ) : (
              <ul className="space-y-1.5 text-xs">
                {trustedDevices.map((d) => (
                  <li key={d.id} className="flex justify-between text-slate-300">
                    <span>{d.custom_name || d.hostname || d.ip_address}</span>
                    <span className="font-mono text-cyan-300">{d.mac_address || d.ip_address}</span>
                  </li>
                ))}
              </ul>
            )}
          </GlassCard>
        </div>
      </div>
    </div>
  );
};
