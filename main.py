from contextlib import asynccontextmanager
from fastapi import FastAPI, Query, Request, WebSocket, WebSocketDisconnect, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from app.config import get_settings
from app.database import Base, SessionLocal, engine
from app.routes import (
    alerts,
    assistant,
    auth,
    dashboard,
    devices,
    network,
    reports,
    scanner,
    settings as settings_router,
    threats,
    vulnerabilities,
)
from app.security.authentication import decode_access_token
from app.security.permissions import rate_limiter
from app.services.threat_detection import ensure_default_threat_rules
from app.utils.logger import get_logger
from app.websocket.manager import ws_manager

settings = get_settings()
logger = get_logger("matrixx.main")


@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        ensure_default_threat_rules(db)
    finally:
        db.close()
    logger.info("MATRIXX backend initialized (env=%s)", settings.APP_ENV)
    yield
    logger.info("MATRIXX backend shutting down")


app = FastAPI(
    title="MATRIXX Cybersecurity Platform API",
    description="AI-Powered Wi-Fi Threat Detection & Vulnerability Identification Platform",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins_list,
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE", "OPTIONS"],
    allow_headers=["*"],
)


@app.middleware("http")
async def apply_rate_limit(request: Request, call_next):
    if request.url.path.startswith("/api/"):
        rate_limiter.check(request)
    try:
        response = await call_next(request)
        return response
    except Exception as exc:
        logger.exception("Unhandled server error: %s", exc)
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content={"detail": "An internal server error occurred."},
        )


@app.get("/api/health", tags=["System"])
def health_check():
    return {"status": "ok", "service": "MATRIXX", "version": "1.0.0"}


@app.websocket("/ws/alerts")
async def alerts_websocket(websocket: WebSocket, token: str = Query(default="")):
    payload = decode_access_token(token) if token else None
    if not payload or "uid" not in payload:
        await websocket.close(code=status.WS_1008_POLICY_VIOLATION)
        return

    user_id = int(payload["uid"])
    await ws_manager.connect(websocket, user_id=user_id)
    try:
        while True:
            # Keep-alive / client ping
            msg = await websocket.receive_text()
            if msg == "ping":
                await websocket.send_text('{"type":"pong"}')
    except WebSocketDisconnect:
        ws_manager.disconnect(websocket)
    except Exception:
        ws_manager.disconnect(websocket)


app.include_router(auth.router)
app.include_router(dashboard.router)
app.include_router(network.router)
app.include_router(devices.router)
app.include_router(scanner.router)
app.include_router(vulnerabilities.router)
app.include_router(threats.router)
app.include_router(alerts.router)
app.include_router(reports.router)
app.include_router(assistant.router)
app.include_router(settings_router.router)
