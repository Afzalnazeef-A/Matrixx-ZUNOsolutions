import React, { createContext, useCallback, useContext, useEffect, useState } from "react";
import { api } from "../services/api";
import { buildAlertsWsUrl } from "../services/websocket";
import { AlertItem } from "../types";
import { useAuth } from "./AuthContext";

interface AlertContextValue {
  alerts: AlertItem[];
  unreadCount: number;
  wsConnected: boolean;
  latestToast: AlertItem | null;
  dismissToast: () => void;
  refreshAlerts: () => Promise<void>;
  markAsRead: (alertId: number) => Promise<void>;
  resolveAlert: (alertId: number) => Promise<void>;
  markAllRead: () => Promise<void>;
}

const AlertContext = createContext<AlertContextValue | undefined>(undefined);

export const AlertProvider: React.FC<{ children: React.ReactNode }> = ({ children }) => {
  const { token, user } = useAuth();
  const [alerts, setAlerts] = useState<AlertItem[]>([]);
  const [wsConnected, setWsConnected] = useState(false);
  const [latestToast, setLatestToast] = useState<AlertItem | null>(null);

  const refreshAlerts = useCallback(async () => {
    if (!token) return;
    try {
      const res = await api.get<AlertItem[]>("/api/alerts");
      setAlerts(res.data);
    } catch {
      // handled gracefully
    }
  }, [token]);

  useEffect(() => {
    if (!token || !user) {
      setAlerts([]);
      setWsConnected(false);
      return;
    }

    refreshAlerts();

    let ws: WebSocket | null = null;
    let reconnectTimer: number | undefined;
    let pingTimer: number | undefined;
    let stopped = false;

    const connect = () => {
      if (stopped) return;
      ws = new WebSocket(buildAlertsWsUrl(token));

      ws.onopen = () => {
        setWsConnected(true);
        pingTimer = window.setInterval(() => {
          if (ws?.readyState === WebSocket.OPEN) {
            ws.send("ping");
          }
        }, 25000);
      };

      ws.onmessage = (event) => {
        try {
          const parsed = JSON.parse(event.data);
          if (parsed.type === "new_alert" && parsed.data) {
            const incoming = parsed.data as AlertItem;
            setAlerts((prev) => [incoming, ...prev.filter((a) => a.id !== incoming.id)]);
            setLatestToast(incoming);
          }
        } catch {
          // ignore malformed messages
        }
      };

      ws.onclose = () => {
        setWsConnected(false);
        if (pingTimer) window.clearInterval(pingTimer);
        if (!stopped) {
          reconnectTimer = window.setTimeout(connect, 4000);
        }
      };

      ws.onerror = () => {
        ws?.close();
      };
    };

    connect();

    return () => {
      stopped = true;
      if (reconnectTimer) window.clearTimeout(reconnectTimer);
      if (pingTimer) window.clearInterval(pingTimer);
      ws?.close();
    };
  }, [token, user, refreshAlerts]);

  const markAsRead = async (alertId: number) => {
    const res = await api.patch<AlertItem>(`/api/alerts/${alertId}`, { is_read: true });
    setAlerts((prev) => prev.map((a) => (a.id === alertId ? res.data : a)));
  };

  const resolveAlert = async (alertId: number) => {
    const res = await api.patch<AlertItem>(`/api/alerts/${alertId}`, {
      is_resolved: true,
      is_read: true,
    });
    setAlerts((prev) => prev.map((a) => (a.id === alertId ? res.data : a)));
  };

  const markAllRead = async () => {
    await api.post("/api/alerts/read-all");
    setAlerts((prev) => prev.map((a) => ({ ...a, is_read: true })));
  };

  const unreadCount = alerts.filter((a) => !a.is_read && !a.is_resolved).length;

  return (
    <AlertContext.Provider
      value={{
        alerts,
        unreadCount,
        wsConnected,
        latestToast,
        dismissToast: () => setLatestToast(null),
        refreshAlerts,
        markAsRead,
        resolveAlert,
        markAllRead,
      }}
    >
      {children}
    </AlertContext.Provider>
  );
};

export function useAlerts() {
  const ctx = useContext(AlertContext);
  if (!ctx) throw new Error("useAlerts must be used inside AlertProvider");
  return ctx;
}
