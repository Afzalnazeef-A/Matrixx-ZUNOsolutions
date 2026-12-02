from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.database import get_db
from app.models.entities import NetworkScan, User
from app.schemas.network import NetworkScanSummary
from app.security.permissions import get_current_user

router = APIRouter(prefix="/api/scanner", tags=["Scanner"])


@router.get("/history", response_model=list[NetworkScanSummary])
def get_scan_history(
    limit: int = 20,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    scans = (
        db.query(NetworkScan)
        .order_by(NetworkScan.started_at.desc())
        .limit(min(max(limit, 1), 100))
        .all()
    )
    return [NetworkScanSummary.model_validate(s) for s in scans]
