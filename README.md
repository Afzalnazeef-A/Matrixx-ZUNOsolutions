# MATRIXX — AI-Powered Wi-Fi Threat Detection & Vulnerability Identification Platform

MATRIXX is a full-stack cybersecurity monitoring, local Wi-Fi vulnerability assessment, threat detection, and real-time warning platform built with **React + TypeScript + Vite + Tailwind CSS** and **Python FastAPI + SQLAlchemy + Scapy/Nmap/Psutil + Google Gemini Flash**.

> **Authorization Notice:** MATRIXX is strictly designed for monitoring and auditing networks and devices for which you hold explicit authorization. It never performs deauthentication, credential interception, Wi-Fi password cracking, or denial-of-service attacks.

## Architecture Overview

- **Frontend (`frontend/`)**: React 18, TypeScript, Vite, Tailwind CSS, Framer Motion, Lucide React, Recharts, React Router, Axios, and WebSockets (`/ws/alerts`).
- **Backend (`backend/`)**: Python 3.12+, FastAPI, Uvicorn, Pydantic v2, SQLAlchemy ORM (SQLite local / PostgreSQL production), bcrypt + JWT authentication, ReportLab PDF generation, and Google Gemini Flash integration.
- **Security & Network Services**:
  - `wifi_analysis.py`: Queries Windows WLAN (`netsh wlan show interfaces`) or Linux `nmcli` safely (`shell=False`) for SSID, authentication, cipher, and signal strength.
  - `network_discovery.py`: Uses `psutil`, Nmap (when installed), and OS ARP + TCP socket fallback for authorized subnet discovery.
  - `vulnerability_engine.py`: Evidence-only checks for Open/WEP/WPA/WPA2/WPA3, router management exposure, and open ports; explicitly marks incomplete checks.
  - `threat_detection.py`: Configurable rule engine (`unexpected_device`, `suspicious_port_activity`, `arp_anomaly`, `traffic_spike`, `config_change`).
  - `packet_monitor.py`: Uses Scapy/PyShark when Npcap/TShark and permissions allow, falling back cleanly to `psutil` network metadata monitoring.
  - `gemini_service.py`: Grounded Google Gemini Flash assistant using live database scan context.

## Quick Start (Windows 11)

See `WINDOWS_11_SETUP.md` for full step-by-step instructions, optional Nmap/Npcap/Wireshark setup, and testing commands.

### Backend
```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
copy .env.example .env
uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

### Frontend
```powershell
cd frontend
npm install
copy .env.example .env
npm run dev
```

Open `http://localhost:5173` in your browser and register your analyst account.
