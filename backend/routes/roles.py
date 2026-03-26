from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from ..database import get_db
from ..models import Resource, ResourceCreate, ResourceOut, Role, RoleCreate, RoleOut
from ..security import get_current_user, require_roles

router = APIRouter(prefix="", tags=["roles"])


@router.post("/roles", response_model=RoleOut)
def create_role(
    payload: RoleCreate,
    db: Session = Depends(get_db),
    _user: dict = Depends(require_roles({"admin"})),
) -> RoleOut:
    existing = db.execute(select(Role).where(Role.name == payload.name)).scalar_one_or_none()
    if existing:
        raise HTTPException(status_code=409, detail="Role already exists")

    role = Role(**payload.model_dump())
    db.add(role)
    db.commit()
    db.refresh(role)
    return RoleOut(id=role.id, **payload.model_dump())


@router.get("/roles", response_model=list[RoleOut])
def list_roles(db: Session = Depends(get_db), _user: dict = Depends(get_current_user)) -> list[RoleOut]:
    rows = db.execute(select(Role).order_by(Role.id.asc())).scalars().all()
    return [
        RoleOut(id=row.id, name=row.name, description=row.description, is_privileged=row.is_privileged)
        for row in rows
    ]


@router.post("/resources", response_model=ResourceOut)
def create_resource(
    payload: ResourceCreate,
    db: Session = Depends(get_db),
    _user: dict = Depends(require_roles({"admin"})),
) -> ResourceOut:
    existing = db.execute(select(Resource).where(Resource.name == payload.name)).scalar_one_or_none()
    if existing:
        raise HTTPException(status_code=409, detail="Resource already exists")

    resource = Resource(**payload.model_dump())
    db.add(resource)
    db.commit()
    db.refresh(resource)
    return ResourceOut(id=resource.id, **payload.model_dump())


@router.get("/resources", response_model=list[ResourceOut])
def list_resources(db: Session = Depends(get_db), _user: dict = Depends(get_current_user)) -> list[ResourceOut]:
    rows = db.execute(select(Resource).order_by(Resource.id.asc())).scalars().all()
    return [
        ResourceOut(id=row.id, name=row.name, resource_type=row.resource_type, sensitivity=row.sensitivity)
        for row in rows
    ]
