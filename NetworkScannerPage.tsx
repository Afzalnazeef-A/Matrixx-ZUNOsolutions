import React, { useEffect, useState } from "react";
import { CheckCircle2, Info, Play, Radar, RefreshCw, Wifi } from "lucide-react";
import { GlassCard } from "../components/GlassCard";
import { api, getApiErrorMessage } from "../services/api";
import {
  DeviceItem,
  NetworkCapabilities,
  NetworkInterfaceInfo,
  NetworkScanSummary,
  WifiStatusInfo,
} from "../types";

export const NetworkScannerPage: React.FC = () => {
  const [interfaces, setInterfaces] = useState<NetworkInterfaceInfo[]>([]);
  const [selectedIface, setSelectedIface] = useState<string>("");
  const [subnetInput, setSubnetInput] = useState<string>("");
  const [portScan, setPortScan] = useState<boolean>(true);
  const [authorized, setAuthorized] = useState<boolean>(true);

  const [wifi, setWifi] = useState<WifiStatusInfo | null>(null);
  const [caps, setCaps] = useState<NetworkCapabilities | null>(null);
  const [scanResult, setScanResult] = useState<NetworkScanSummary | null>(null);
  const [devices, setDevices] = useState<DeviceItem[]>([]);

  const [loadingInit, setLoadingInit] = useState(true);
  const [scanning, setScanning] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const loadEnvironment = async () => {
    setLoadingInit(true);
    setError(null);
    try {
      const [ifRes, wifiRes, capRes, devRes] = await Promise.all([
        api.get<NetworkInterfaceInfo[]>("/api/network/interfaces"),
        api.get<WifiStatusInfo>("/api/network/wifi"),
        api.get<NetworkCapabilities>("/api/network/capabilities"),
        api.get<DeviceItem[]>("/api/devices"),
      ]);
      setInterfaces(ifRes.data);
      setWifi(wifiRes.data);
      setCaps(capRes.data);
      setDevices(devRes.data);

      if (ifRes.data.length > 0 && !selectedIface) {
        const preferred = ifRes.data.find((i) => i.is_up && i.is_wireless) || ifRes.data[0];
        setSelectedIface(preferred.name);
        setSubnetInput(preferred.subnet_cidr || "");
      }
    } catch (err) {
      setError(getApiErrorMessage(err, "Unable to query local network interfaces."));
    } finally {
      setLoadingInit(false);
    }
  };

  useEffect(() => {
    loadEnvironment();
  }, []);

  const handleIfaceChange = (name: string) => {
    setSelectedIface(name);
    const found = interfaces.find((i) => i.name === name);
    if (found?.subnet_cidr) setSubnetInput(found.subnet_cidr);
  };

  const handleRunScan = async () => {
    if (!selectedIface) return;
    setScanning(true);
    setError(null);
    try {
      const res = await api.post<NetworkScanSummary>("/api/network/scan", {
        interface_name: selectedIface,
        subnet_cidr: subnetInput || undefined,
        port_scan: portScan,
        authorized_confirmation: authorized,
      });
      setScanResult(res.data);
      const devRes = await api.get<DeviceItem[]>("/api/devices");
      setDevices(devRes.data);
    } catch (err) {
      setError(getApiErrorMessage(err, "Network scan failed."));
    } finally {
      setScanning(false);
    }
  };

  const currentIface = interfaces.find((i) => i.name === selectedIface);

  return (
    <div className="space-y-6">
      <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-3">
        <div>
          <h1 className="text-2xl font-bold text-white">Authorized Network Scanner</h1>
          <p className="text-xs text-slate-400">
            Backend-driven local interface, Wi-Fi adapter, and subnet discovery
          </p>
        </div>
        <button
          onClick={loadEnvironment}
          className="inline-flex items-center gap-2 px-3.5 py-2 rounded-xl bg-slate-900 border border-cyan-500/25 text-xs text-cyan-300 hover:bg-slate-800"
        >
          <RefreshCw className={`w-3.5 h-3.5 ${loadingInit ? "animate-spin" : ""}`} />
          Refresh Interfaces
        </button>
      </div>

      {error && (
        <div className="p-3.5 rounded-xl bg-rose-500/15 border border-rose-500/40 text-xs text-rose-200">
          {error}
        </div>
      )}

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        <GlassCard className="lg:col-span-2 space-y-4">
          <div className="flex items-center gap-2 text-sm font-semibold text-white">
            <Radar className="w-4 h-4 text-cyan-400" />
            <span>Scan Configuration</span>
          </div>

          <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
            <div>
              <label className="block text-xs text-slate-400 mb-1.5">Network Interface</label>
              <select
                value={selectedIface}
                onChange={(e) => handleIfaceChange(e.target.value)}
                className="w-full px-3 py-2.5 rounded-xl bg-slate-900 border border-slate-700 text-sm text-white focus:border-cyan-400 focus:outline-none"
              >
                {interfaces.map((iface) => (
                  <option key={iface.name} value={iface.name}>
                    {iface.name} ({iface.ip_address}) {iface.is_wireless ? "[Wi-Fi]" : "[Wired]"}
                  </option>
                ))}
              </select>
            </div>

            <div>
              <label className="block text-xs text-slate-400 mb-1.5">Target Local Subnet (CIDR)</label>
              <input
                type="text"
                value={subnetInput}
                onChange={(e) => setSubnetInput(e.target.value)}
                placeholder="192.168.1.0/24"
                className="w-full px-3 py-2.5 rounded-xl bg-slate-900 border border-slate-700 text-sm font-mono text-white focus:border-cyan-400 focus:outline-none"
              />
            </div>
          </div>

          {currentIface && (
            <div className="grid grid-cols-2 sm:grid-cols-4 gap-3 p-3 rounded-xl bg-slate-900/70 border border-slate-800 text-xs">
              <div>
                <span className="text-slate-400 block">Local IP</span>
                <span className="font-mono text-cyan-300">{currentIface.ip_address}</span>
              </div>
              <div>
                <span className="text-slate-400 block">Netmask</span>
                <span className="font-mono text-slate-200">{currentIface.netmask || "N/A"}</span>
              </div>
              <div>
                <span className="text-slate-400 block">Adapter MAC</span>
                <span className="font-mono text-slate-200">{currentIface.mac_address || "N/A"}</span>
              </div>
              <div>
                <span className="text-slate-400 block">Link Status</span>
                <span className={currentIface.is_up ? "text-emerald-400 font-semibold" : "text-rose-400"}>
                  {currentIface.is_up ? "UP" : "DOWN"}
                </span>
              </div>
            </div>
          )}

          <div className="flex flex-wrap items-center gap-5 text-xs text-slate-300">
            <label className="inline-flex items-center gap-2 cursor-pointer">
              <input
                type="checkbox"
                checked={portScan}
                onChange={(e) => setPortScan(e.target.checked)}
                className="accent-cyan-400"
              />
              <span>Audit common service ports</span>
            </label>
            <label className="inline-flex items-center gap-2 cursor-pointer">
              <input
                type="checkbox"
                checked={authorized}
                onChange={(e) => setAuthorized(e.target.checked)}
                className="accent-cyan-400"
              />
              <span>I confirm authorization to scan this local network</span>
            </label>
          </div>

          <button
            onClick={handleRunScan}
            disabled={scanning || !selectedIface || !authorized}
            className="inline-flex items-center gap-2 px-5 py-2.5 rounded-xl font-semibold text-sm text-slate-950 bg-gradient-to-r from-cyan-400 to-blue-400 hover:opacity-95 disabled:opacity-50 transition"
          >
            <Play className="w-4 h-4" />
            {scanning ? "Scanning Subnet & Auditing Ports..." : "Start Authorized Scan"}
          </button>

          {scanning && (
            <div className="w-full h-1.5 rounded-full bg-slate-800 overflow-hidden">
              <div className="h-full w-1/2 bg-gradient-to-r from-cyan-400 via-blue-500 to-fuchsia-500 animate-pulse" />
            </div>
          )}
        </GlassCard>

        {/* Wi-Fi & Capabilities */}
        <GlassCard className="space-y-4">
          <div className="flex items-center gap-2 text-sm font-semibold text-white">
            <Wifi className="w-4 h-4 text-cyan-400" />
            <span>Wi-Fi & Engine Status</span>
          </div>

          {wifi?.available ? (
            <div className="space-y-1.5 text-xs">
              <div className="flex justify-between">
                <span className="text-slate-400">SSID</span>
                <span className="font-mono text-cyan-300">{wifi.ssid}</span>
              </div>
              <div className="flex justify-between">
                <span className="text-slate-400">Security</span>
                <span className="font-mono text-white">{wifi.authentication}</span>
              </div>
              <div className="flex justify-between">
                <span className="text-slate-400">Cipher</span>
                <span className="font-mono text-white">{wifi.cipher || "N/A"}</span>
              </div>
              <div className="flex justify-between">
                <span className="text-slate-400">Signal</span>
                <span className="font-mono text-emerald-300">{wifi.signal_percent ?? "N/A"}%</span>
              </div>
            </div>
          ) : (
            <div className="p-3 rounded-xl bg-amber-500/10 border border-amber-500/30 text-xs text-amber-200 flex gap-2">
              <Info className="w-4 h-4 shrink-0 mt-0.5" />
              <span>{wifi?.limitation_note || "Wi-Fi adapter details unavailable."}</span>
            </div>
          )}

          {caps && (
            <div className="pt-3 border-t border-slate-800 space-y-1.5 text-xs">
              <div className="flex justify-between">
                <span className="text-slate-400">Nmap Engine</span>
                <span className={caps.nmap_available ? "text-emerald-400" : "text-amber-300"}>
                  {caps.nmap_available ? "Installed" : "Fallback (Socket+ARP)"}
                </span>
              </div>
              <div className="flex justify-between">
                <span className="text-slate-400">Scapy / PyShark</span>
                <span className="text-slate-200">
                  {caps.scapy_available ? "Scapy Ready" : "Metadata Mode"}
                </span>
              </div>
              <p className="text-[11px] text-slate-400 pt-1">{caps.npcap_hint}</p>
            </div>
          )}
        </GlassCard>
      </div>

      {scanResult && (
        <GlassCard className="border-emerald-500/30">
          <div className="flex flex-wrap items-center justify-between gap-2 mb-2">
            <div className="flex items-center gap-2 text-emerald-300 font-semibold text-sm">
              <CheckCircle2 className="w-4 h-4" />
              <span>Scan Completed: {scanResult.scan_identifier}</span>
            </div>
            <span className="text-xs font-mono text-slate-400">Mode: {scanResult.scanner_mode}</span>
          </div>
          <p className="text-xs text-slate-300">
            Found <b>{scanResult.devices_found}</b> device(s), <b>{scanResult.vulnerabilities_found}</b>{" "}
            vulnerability finding(s), and <b>{scanResult.threats_found}</b> threat signal(s). Updated
            Security Score: <b className="text-cyan-300">{scanResult.security_score}/100</b>.
          </p>
          {scanResult.notes && <p className="mt-1.5 text-[11px] text-amber-300">{scanResult.notes}</p>}
        </GlassCard>
      )}

      {/* Discovered Devices Table */}
      <GlassCard>
        <h2 className="text-sm font-semibold text-white mb-4">Discovered Local Devices ({devices.length})</h2>
        <div className="overflow-x-auto">
          <table className="w-full text-left text-xs">
            <thead>
              <tr className="border-b border-slate-800 text-slate-400 font-mono">
                <th className="py-2.5 pr-4">IP Address</th>
                <th className="py-2.5 pr-4">MAC Address</th>
                <th className="py-2.5 pr-4">Hostname</th>
                <th className="py-2.5 pr-4">Vendor</th>
                <th className="py-2.5 pr-4">Open Ports</th>
                <th className="py-2.5">Status</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-800/70">
              {devices.length === 0 ? (
                <tr>
                  <td colSpan={6} className="py-6 text-center text-slate-400">
                    No devices discovered yet. Start an authorized scan above.
                  </td>
                </tr>
              ) : (
                devices.map((dev) => (
                  <tr key={dev.id} className="hover:bg-slate-900/50">
                    <td className="py-2.5 pr-4 font-mono text-cyan-300">{dev.ip_address}</td>
                    <td className="py-2.5 pr-4 font-mono text-slate-300">{dev.mac_address || "Unavailable"}</td>
                    <td className="py-2.5 pr-4 text-slate-200">{dev.custom_name || dev.hostname || "Unknown"}</td>
                    <td className="py-2.5 pr-4 text-slate-400">{dev.vendor || "Unknown"}</td>
                    <td className="py-2.5 pr-4 font-mono text-slate-300">
                      {dev.open_ports.length > 0 ? dev.open_ports.join(", ") : "None"}
                    </td>
                    <td className="py-2.5">
                      <span className="px-2 py-0.5 rounded-full text-[11px] bg-emerald-500/15 text-emerald-300 border border-emerald-500/30">
                        {dev.status}
                      </span>
                    </td>
                  </tr>
                ))
              )}
            </tbody>
          </table>
        </div>
      </GlassCard>
    </div>
  );
};
