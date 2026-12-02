from fastapi import APIRouter, Depends, HTTPException, Response, status
from sqlalchemy.orm import Session
from app.database import get_db
from app.models.entities import SecurityReport, User
from app.schemas.report import ReportGenerateRequest, SecurityReportResponse
from app.security.permissions import get_current_user
from app.services.report_generator import generate_security_report, render_report_pdf

router = APIRouter(prefix="/api/reports", tags=["Reports"])


@router.get("", response_model=list[SecurityReportResponse])
def list_reports(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    reports = db.query(SecurityReport).order_by(SecurityReport.generated_at.desc()).all()
    return [SecurityReportResponse.model_validate(r) for r in reports]


@router.post("/generate", response_model=SecurityReportResponse, status_code=status.HTTP_201_CREATED)
def create_report(
    payload: ReportGenerateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    report = generate_security_report(
        db,
        user_id=current_user.id,
        title=payload.title,
        scan_identifier=payload.scan_identifier,
    )
    return SecurityReportResponse.model_validate(report)


@router.get("/{report_id}/pdf")
def download_report_pdf(
    report_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    report = db.query(SecurityReport).filter(SecurityReport.id == report_id).first()
    if not report:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Report not found.")

    pdf_bytes = render_report_pdf(report)
    filename = f"{report.report_identifier}.pdf"
    return Response(
        content=pdf_bytes,
        media_type="application/pdf",
        headers={"Content-Disposition": f'attachment; filename="{filename}"'},
    )
