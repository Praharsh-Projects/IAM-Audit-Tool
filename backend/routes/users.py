from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from ..database import get_db
from ..models import AuditLog, UserAccount, UserCreate, UserOut
from ..security import get_current_user, require_roles

router = APIRouter(prefix="", tags=["users"])


@router.post("/users", response_model=UserOut)
def create_user(
    payload: UserCreate,
    db: Session = Depends(get_db),
    actor: dict = Depends(require_roles({"admin", "reviewer"})),
) -> UserOut:
    existing = db.execute(select(UserAccount).where(UserAccount.username == payload.username)).scalar_one_or_none()
    if existing:
        raise HTTPException(status_code=409, detail="Username already exists")

    user = UserAccount(**payload.model_dump())
    db.add(user)
    db.flush()
    db.add(AuditLog(event_type="USER_CREATED", actor=actor["username"], details=f"Created user {user.username}"))
    db.commit()
    db.refresh(user)

    return UserOut(
        id=user.id,
        username=user.username,
        email=user.email,
        department=user.department,
        access_level=user.access_level,
        status=user.status,
    )


@router.get("/users", response_model=list[UserOut])
def list_users(db: Session = Depends(get_db), _user: dict = Depends(get_current_user)) -> list[UserOut]:
    rows = db.execute(select(UserAccount).order_by(UserAccount.id.asc())).scalars().all()
    return [
        UserOut(
            id=row.id,
            username=row.username,
            email=row.email,
            department=row.department,
            access_level=row.access_level,
            status=row.status,
        )
        for row in rows
    ]
