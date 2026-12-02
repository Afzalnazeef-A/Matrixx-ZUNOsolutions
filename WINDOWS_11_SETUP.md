# MATRIXX — Windows 11 Installation & Execution Guide

## 1. Prerequisites
- **Python 3.12+** (check with `python --version`)
- **Node.js 18+ & npm** (check with `node --version` and `npm --version`)
- **Optional Security Tools**:
  - **Nmap** (`https://nmap.org/download.html`): Enables deeper OS/service fingerprinting. If omitted, MATRIXX automatically falls back to OS ARP cache + TCP socket probing.
  - **Npcap** (`https://npcap.com/`): Required on Windows 11 for raw Scapy packet capture. Install with **"Install Npcap in WinPcap API-compatible Mode"** checked.
  - **Wireshark / TShark** (`https://www.wireshark.org/`): Optional for PyShark inspection. If omitted, MATRIXX runs in `metadata_fallback` mode via `psutil` and clearly reports this status in the UI.

## 2. Backend Setup (PowerShell)
```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install --upgrade pip
pip install -r requirements.txt
copy .env.example .env
```

Edit `backend\.env`:
- Set a strong random `JWT_SECRET_KEY`.
- Add your `GEMINI_API_KEY` from Google AI Studio to enable Gemini Flash AI responses.

Start the FastAPI backend:
```powershell
uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```
API docs are available at `http://127.0.0.1:8000/docs`.

## 3. Frontend Setup (New PowerShell Terminal)
```powershell
cd frontend
npm install
copy .env.example .env
npm run dev
```
Open `http://localhost:5173`.

## 4. Running Tests
### Backend (Pytest)
```powershell
cd backend
.\.venv\Scripts\Activate.ps1
pytest -v
```

### Frontend (Vitest)
```powershell
cd frontend
npm test
```

## 5. Production Database (PostgreSQL)
Update `DATABASE_URL` in `backend\.env`:
```env
DATABASE_URL=postgresql+psycopg2://matrixx_user:strong_password@localhost:5432/matrixx
```
