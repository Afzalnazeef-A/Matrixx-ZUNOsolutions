import React, { useEffect, useState } from "react";
import { Bot, Send, Sparkles, Trash2 } from "lucide-react";
import { GlassCard } from "../components/GlassCard";
import { api, getApiErrorMessage } from "../services/api";
import { ChatMessageItem } from "../types";

const QUICK_PROMPTS = [
  "Summarize my latest Wi-Fi scan findings and security score.",
  "Explain the severity of the open vulnerabilities detected.",
  "How should I harden my Wi-Fi router configuration?",
  "Help me review unfamiliar devices on my network.",
];

export const AssistantPage: React.FC = () => {
  const [messages, setMessages] = useState<ChatMessageItem[]>([]);
  const [input, setInput] = useState("");
  const [sending, setSending] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const loadHistory = async () => {
    try {
      const res = await api.get<ChatMessageItem[]>("/api/assistant/history");
      setMessages(res.data);
    } catch (err) {
      setError(getApiErrorMessage(err, "Failed to load chat history."));
    }
  };

  useEffect(() => {
    loadHistory();
  }, []);

  const sendMessage = async (text: string) => {
    const trimmed = text.trim();
    if (!trimmed) return;
    setSending(true);
    setError(null);
    setInput("");

    const tempUser: ChatMessageItem = {
      id: Date.now(),
      role: "user",
      message: trimmed,
      created_at: new Date().toISOString(),
    };
    setMessages((prev) => [...prev, tempUser]);

    try {
      const res = await api.post<ChatMessageItem>("/api/assistant/chat", {
        message: trimmed,
        include_live_context: true,
      });
      setMessages((prev) => [...prev, res.data]);
    } catch (err) {
      setError(getApiErrorMessage(err, "Assistant request failed."));
    } finally {
      setSending(false);
    }
  };

  const clearHistory = async () => {
    await api.delete("/api/assistant/history");
    setMessages([]);
  };

  return (
    <div className="space-y-5 flex flex-col h-[calc(100vh-8.5rem)]">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold text-white flex items-center gap-2">
            <Bot className="w-6 h-6 text-cyan-400" />
            <span>MATRIXX AI Security Assistant</span>
          </h1>
          <p className="text-xs text-slate-400">
            Powered by Google Gemini Flash • Grounded strictly in your live backend scan context
          </p>
        </div>
        <button
          onClick={clearHistory}
          className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-xl bg-slate-900 border border-slate-700 text-xs text-slate-300 hover:text-rose-300"
        >
          <Trash2 className="w-3.5 h-3.5" /> Clear Chat
        </button>
      </div>

      {error && (
        <div className="p-3 rounded-xl bg-rose-500/15 border border-rose-500/40 text-xs text-rose-200">
          {error}
        </div>
      )}

      <GlassCard className="flex-1 flex flex-col overflow-hidden p-4">
        <div className="flex-1 overflow-y-auto space-y-4 pr-1">
          {messages.length === 0 ? (
            <div className="h-full flex flex-col items-center justify-center text-center max-w-lg mx-auto space-y-4">
              <Sparkles className="w-10 h-10 text-cyan-400" />
              <div>
                <h2 className="text-base font-semibold text-white">Ask MATRIXX AI About Your Network</h2>
                <p className="text-xs text-slate-400 mt-1">
                  I analyze your real backend scan results, vulnerabilities, and alerts without fabricating findings.
                </p>
              </div>
              <div className="grid grid-cols-1 sm:grid-cols-2 gap-2 w-full">
                {QUICK_PROMPTS.map((q) => (
                  <button
                    key={q}
                    onClick={() => sendMessage(q)}
                    className="p-2.5 rounded-xl bg-slate-900/90 border border-cyan-500/20 hover:border-cyan-400/50 text-left text-xs text-slate-200 transition"
                  >
                    {q}
                  </button>
                ))}
              </div>
            </div>
          ) : (
            messages.map((m) => (
              <div
                key={m.id}
                className={`flex ${m.role === "user" ? "justify-end" : "justify-start"}`}
              >
                <div
                  className={`max-w-[85%] rounded-2xl px-4 py-3 text-xs whitespace-pre-wrap leading-relaxed ${
                    m.role === "user"
                      ? "bg-gradient-to-r from-cyan-500/25 to-blue-500/25 border border-cyan-400/30 text-white"
                      : "bg-slate-900/90 border border-slate-800 text-slate-200"
                  }`}
                >
                  {m.message}
                  {m.model_used && (
                    <div className="mt-2 pt-1.5 border-t border-slate-800 text-[10px] font-mono text-slate-400">
                      Model: {m.model_used}
                    </div>
                  )}
                </div>
              </div>
            ))
          )}
        </div>

        <form
          onSubmit={(e) => {
            e.preventDefault();
            sendMessage(input);
          }}
          className="mt-4 pt-3 border-t border-slate-800 flex gap-2"
        >
          <input
            type="text"
            value={input}
            onChange={(e) => setInput(e.target.value)}
            placeholder="Ask about a vulnerability, unfamiliar device, or router hardening..."
            className="flex-1 px-4 py-2.5 rounded-xl bg-slate-900 border border-slate-700 focus:border-cyan-400 focus:outline-none text-sm text-white"
          />
          <button
            type="submit"
            disabled={sending || !input.trim()}
            className="px-4 py-2.5 rounded-xl bg-gradient-to-r from-cyan-400 to-blue-400 text-slate-950 font-semibold text-sm inline-flex items-center gap-1.5 disabled:opacity-50"
          >
            <Send className="w-4 h-4" />
            {sending ? "Thinking..." : "Send"}
          </button>
        </form>
      </GlassCard>
    </div>
  );
};
