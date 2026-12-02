from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.database import get_db
from app.models.entities import Alert, Device, TrustedDevice, User, Vulnerability
from app.schemas.device import DeviceResponse, DeviceUpdateRequest
from app.security.permissions import get_current_user

router = APIRouter(prefix="/api/devices", tags=["Devices"])


@router.get("", response_model=list[DeviceResponse])
def list_devices(
    trust_status: str | None = None,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    query = db.query(Device)
    if trust_status:
        query = query.filter(Device.trust_status == trust_status)
    return [DeviceResponse.model_validate(d) for d in query.order_by(Device.last_seen_at.desc()).all()]


@router.get("/{device_id}")
def get_device_detail(
    device_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    device = db.query(Device).filter(Device.id == device_id).first()
    if not device:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Device not found.")

    vulns = db.query(Vulnerability).filter(Vulnerability.device_id == device.id).all()
    alerts = db.query(Alert).filter(Alert.device_id == device.id).order_by(Alert.detected_at.desc()).all()

    return {
        "device": DeviceResponse.model_validate(device),
        "vulnerabilities": [
            {
                "id": v.id,
                "name": v.name,
                "severity": v.severity,
                "affected_target": v.affected_target,
                "detected_at": v.detected_at,
            }
            for v in vulns
        ],
        "alerts": [
            {
                "id": a.id,
                "title": a.title,
                "severity": a.severity,
                "is_resolved": a.is_resolved,
                "detected_at": a.detected_at,
            }
            for a in alerts
        ],
    }


@router.patch("/{device_id}", response_model=DeviceResponse)
def update_device(
    device_id: int,
    payload: DeviceUpdateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    device = db.query(Device).filter(Device.id == device_id).first()
    if not device:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Device not found.")

    if payload.custom_name is not None:
        device.custom_name = payload.custom_name.strip() or None
    if payload.device_type is not None:
        device.device_type = payload.device_type.strip()
    if payload.trust_status is not None:
        device.trust_status = payload.trust_status
        existing_trust = (
            db.query(TrustedDevice)
            .filter(TrustedDevice.user_id == current_user.id, TrustedDevice.device_id == device.id)
            .first()
        )
        if payload.trust_status == "trusted":
            if not existing_trust:
                db.add(
                    TrustedDevice(
                        user_id=current_user.id,
                        device_id=device.id,
                        mac_address=device.mac_address,
                        ip_address=device.ip_address,
                        label=device.custom_name or device.hostname or device.ip_address,
                        notes=payload.notes,
                    )
                )
        elif existing_trust:
            db.delete(existing_trust)

    db.commit()
    db.refresh(device)
    return DeviceResponse.model_validate(device)


@router.delete("/{device_id}/trust", response_model=DeviceResponse)
def remove_device_trust(
    device_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    device = db.query(Device).filter(Device.id == device_id).first()
    if not device:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Device not found.")

    device.trust_status = "unfamiliar"
    db.query(TrustedDevice).filter(
        TrustedDevice.user_id == current_user.id,
        TrustedDevice.device_id == device.id,
    ).delete()
    db.commit()
    db.refresh(device)
    return DeviceResponse.model_validate(device)
