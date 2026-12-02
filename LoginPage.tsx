import React, { useState } from "react";
import { useNavigate } from "react-router-dom";
import { Eye, EyeOff, KeyRound, Lock, Mail, ShieldCheck, User as UserIcon } from "lucide-react";
import { MatrixxLogo } from "../components/MatrixxLogo";
import { useAuth } from "../context/AuthContext";
import { api, getApiErrorMessage } from "../services/api";

type AuthMode = "login" | "register" | "forgot";

export const LoginPage: React.FC = () => {
  const { login, register } = useAuth();
  const navigate = useNavigate();

  const [mode, setMode] = useState<AuthMode>("login");
  const [email, setEmail] = useState("");
  const [fullName, setFullName] = useState("");
  const [password, setPassword] = useState("");
  const [resetToken, setResetToken] = useState("");
  const [newPassword, setNewPassword] = useState("");
  const [resetPreview, setResetPreview] = useState<string | null>(null);
  const [showPassword, setShowPassword] = useState(false);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [info, setInfo] = useState<string | null>(null);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError(null);
    setInfo(null);
    setLoading(true);
    try {
      if (mode === "login") {
        await login(email, password);
        navigate("/");
      } else if (mode === "register") {
        await register(email, fullName, password);
        navigate("/");
      } else if (mode === "forgot") {
        if (!resetPreview) {
          const res = await api.post("/api/auth/forgot-password", { email });
          setInfo(res.data.message);
          if (res.data.reset_token_preview) {
            setResetPreview(res.data.reset_token_preview);
            setResetToken(res.data.reset_token_preview);
          }
        } else {
          const res = await api.post("/api/auth/reset-password", {
            email,
            reset_token: resetToken,
            new_password: newPassword,
          });
          setInfo(res.data.message);
          setResetPreview(null);
          setMode("login");
        }
      }
    } catch (err) {
      setError(getApiErrorMessage(err, "Authentication failed."));
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="min-h-screen bg-[#040711] cyber-grid-bg flex items-center justify-center p-4">
      <div className="w-full max-w-md glass-panel rounded-3xl p-7 border border-cyan-500/25 shadow-[0_0_60px_rgba(34,211,238,0.12)]">
        <div className="flex flex-col items-center text-center mb-6">
          <MatrixxLogo size={44} />
          <p className="mt-3 text-xs font-mono text-slate-400">
            AI-Powered Wi-Fi Threat Detection & Vulnerability Platform
          </p>
        </div>

        <div className="grid grid-cols-3 gap-1 p-1 rounded-xl bg-slate-900/90 border border-slate-800 mb-6 text-xs font-medium">
          {(["login", "register", "forgot"] as AuthMode[]).map((tab) => (
            <button
              key={tab}
              type="button"
              onClick={() => {
                setMode(tab);
                setError(null);
                setInfo(null);
              }}
              className={`py-2 rounded-lg capitalize transition ${
                mode === tab
                  ? "bg-gradient-to-r from-cyan-500/25 to-blue-500/25 text-cyan-200 border border-cyan-400/30"
                  : "text-slate-400 hover:text-slate-200"
              }`}
            >
              {tab === "forgot" ? "Reset" : tab}
            </button>
          ))}
        </div>

        {error && (
          <div className="mb-4 p-3 rounded-xl bg-rose-500/15 border border-rose-500/40 text-xs text-rose-200">
            {error}
          </div>
        )}
        {info && (
          <div className="mb-4 p-3 rounded-xl bg-cyan-500/15 border border-cyan-500/40 text-xs text-cyan-200">
            {info}
          </div>
        )}

        <form onSubmit={handleSubmit} className="space-y-4">
          {mode === "register" && (
            <div>
              <label className="block text-xs font-medium text-slate-300 mb-1.5">Full Name</label>
              <div className="relative">
                <UserIcon className="w-4 h-4 text-slate-400 absolute left-3.5 top-3" />
                <input
                  type="text"
                  required
                  value={fullName}
                  onChange={(e) => setFullName(e.target.value)}
                  placeholder="Alex Mercer"
                  className="w-full pl-10 pr-4 py-2.5 rounded-xl bg-slate-900/90 border border-slate-700/80 focus:border-cyan-400 focus:outline-none text-sm text-white"
                />
              </div>
            </div>
          )}

          <div>
            <label className="block text-xs font-medium text-slate-300 mb-1.5">Email Address</label>
            <div className="relative">
              <Mail className="w-4 h-4 text-slate-400 absolute left-3.5 top-3" />
              <input
                type="email"
                required
                value={email}
                onChange={(e) => setEmail(e.target.value)}
                placeholder="analyst@matrixx.local"
                className="w-full pl-10 pr-4 py-2.5 rounded-xl bg-slate-900/90 border border-slate-700/80 focus:border-cyan-400 focus:outline-none text-sm text-white"
              />
            </div>
          </div>

          {mode !== "forgot" && (
            <div>
              <label className="block text-xs font-medium text-slate-300 mb-1.5">Password</label>
              <div className="relative">
                <Lock className="w-4 h-4 text-slate-400 absolute left-3.5 top-3" />
                <input
                  type={showPassword ? "text" : "password"}
                  required
                  minLength={mode === "register" ? 8 : 1}
                  value={password}
                  onChange={(e) => setPassword(e.target.value)}
                  placeholder="••••••••"
                  className="w-full pl-10 pr-10 py-2.5 rounded-xl bg-slate-900/90 border border-slate-700/80 focus:border-cyan-400 focus:outline-none text-sm text-white"
                />
                <button
                  type="button"
                  onClick={() => setShowPassword((v) => !v)}
                  className="absolute right-3 top-2.5 text-slate-400 hover:text-cyan-300"
                  aria-label="Toggle password visibility"
                >
                  {showPassword ? <EyeOff className="w-4 h-4" /> : <Eye className="w-4 h-4" />}
                </button>
              </div>
            </div>
          )}

          {mode === "forgot" && resetPreview && (
            <>
              <div>
                <label className="block text-xs font-medium text-slate-300 mb-1.5">Reset Token</label>
                <div className="relative">
                  <KeyRound className="w-4 h-4 text-slate-400 absolute left-3.5 top-3" />
                  <input
                    type="text"
                    required
                    value={resetToken}
                    onChange={(e) => setResetToken(e.target.value)}
                    className="w-full pl-10 pr-4 py-2.5 rounded-xl bg-slate-900/90 border border-slate-700/80 text-sm text-white font-mono"
                  />
                </div>
              </div>
              <div>
                <label className="block text-xs font-medium text-slate-300 mb-1.5">New Password</label>
                <input
                  type={showPassword ? "text" : "password"}
                  required
                  minLength={8}
                  value={newPassword}
                  onChange={(e) => setNewPassword(e.target.value)}
                  placeholder="Minimum 8 characters"
                  className="w-full px-4 py-2.5 rounded-xl bg-slate-900/90 border border-slate-700/80 text-sm text-white"
                />
              </div>
            </>
          )}

          <button
            type="submit"
            disabled={loading}
            className="w-full py-2.5 rounded-xl font-semibold text-sm text-slate-950 bg-gradient-to-r from-cyan-400 via-blue-400 to-fuchsia-400 hover:opacity-95 transition disabled:opacity-60 shadow-[0_0_25px_rgba(34,211,238,0.3)]"
          >
            {loading
              ? "Processing..."
              : mode === "login"
              ? "Sign In to MATRIXX"
              : mode === "register"
              ? "Create Security Account"
              : resetPreview
              ? "Confirm Password Reset"
              : "Generate Reset Token"}
          </button>
        </form>

        <div className="mt-5 pt-4 border-t border-slate-800/80 flex items-center justify-center gap-2 text-[11px] text-slate-400">
          <ShieldCheck className="w-3.5 h-3.5 text-cyan-400" />
          <span>Authorized Network Monitoring Only</span>
        </div>
      </div>
    </div>
  );
};
