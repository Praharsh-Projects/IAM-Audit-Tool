from fastapi import APIRouter, Depends, HTTPException, Response
from sqlalchemy import select
from sqlalchemy.orm import Session

from ..database import get_db
from ..models import AccessReview, AuditLog, ReviewCreate, ReviewOut, UserAccount
from ..security import get_current_user, require_roles
from ..services.report_generator import generate_access_review_pdf

router = APIRouter(prefix="", tags=["reviews"])


@router.post("/reviews", response_model=ReviewOut)
def create_review(
    payload: ReviewCreate,
    db: Session = Depends(get_db),
    actor: dict = Depends(require_roles({"admin", "reviewer"})),
) -> ReviewOut:
    user = db.get(UserAccount, payload.user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    review = AccessReview(
        user_id=payload.user_id,
        reviewer=actor["username"],
        status=payload.status,
        notes=payload.notes,
    )
    db.add(review)

    if payload.status.lower() == "revoke":
        user.status = "revoked"

    db.add(
        AuditLog(
            event_type="ACCESS_REVIEW",
            actor=actor["username"],
            details=f"Review for user {user.username}: {payload.status}",
        )
    )
    db.commit()
    db.refresh(review)

    return ReviewOut(
        id=review.id,
        user_id=review.user_id,
        reviewer=review.reviewer,
        status=review.status,
        notes=review.notes,
        reviewed_at=review.reviewed_at,
    )


@router.get("/reviews", response_model=list[ReviewOut])
def list_reviews(db: Session = Depends(get_db), _user: dict = Depends(get_current_user)) -> list[ReviewOut]:
    rows = db.execute(select(AccessReview).order_by(AccessReview.reviewed_at.desc())).scalars().all()
    return [
        ReviewOut(
            id=row.id,
            user_id=row.user_id,
            reviewer=row.reviewer,
            status=row.status,
            notes=row.notes,
            reviewed_at=row.reviewed_at,
        )
        for row in rows
    ]


@router.get("/audit-logs")
def list_audit_logs(db: Session = Depends(get_db), _user: dict = Depends(get_current_user)) -> list[dict]:
    rows = db.execute(select(AuditLog).order_by(AuditLog.created_at.desc())).scalars().all()
    return [
        {
            "id": row.id,
            "event_type": row.event_type,
            "actor": row.actor,
            "details": row.details,
            "created_at": row.created_at,
        }
        for row in rows
    ]


@router.get("/reports/access-review.pdf")
def review_report(db: Session = Depends(get_db), _user: dict = Depends(get_current_user)) -> Response:
    reviews = db.execute(select(AccessReview).order_by(AccessReview.reviewed_at.desc())).scalars().all()
    users = {row.id: row for row in db.execute(select(UserAccount)).scalars().all()}

    entries = [
        {
            "username": users.get(review.user_id).username if users.get(review.user_id) else f"user-{review.user_id}",
            "reviewer": review.reviewer,
            "status": review.status,
            "notes": review.notes,
        }
        for review in reviews
    ]

    pdf_bytes = generate_access_review_pdf(entries)
    return Response(
        content=pdf_bytes,
        media_type="application/pdf",
        headers={"Content-Disposition": "attachment; filename=iam_access_review_report.pdf"},
    )
