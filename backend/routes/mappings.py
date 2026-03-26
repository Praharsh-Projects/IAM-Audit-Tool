from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from ..database import get_db
from ..models import (
    Resource,
    Role,
    RoleResource,
    RoleResourceAssign,
    UserAccount,
    UserRole,
    UserRoleAssign,
)
from ..neo4j_client import Neo4jSync
from ..security import get_current_user, require_roles

router = APIRouter(prefix="", tags=["mappings"])


@router.post("/mappings/user-role")
def assign_user_role(
    payload: UserRoleAssign,
    db: Session = Depends(get_db),
    _user: dict = Depends(require_roles({"admin", "reviewer"})),
) -> dict:
    if not db.get(UserAccount, payload.user_id) or not db.get(Role, payload.role_id):
        raise HTTPException(status_code=404, detail="User or role not found")

    exists = db.execute(
        select(UserRole).where(UserRole.user_id == payload.user_id, UserRole.role_id == payload.role_id)
    ).scalar_one_or_none()
    if exists:
        return {"status": "already_assigned"}

    mapping = UserRole(**payload.model_dump())
    db.add(mapping)
    db.commit()
    return {"status": "assigned", "id": mapping.id}


@router.post("/mappings/role-resource")
def assign_role_resource(
    payload: RoleResourceAssign,
    db: Session = Depends(get_db),
    _user: dict = Depends(require_roles({"admin", "reviewer"})),
) -> dict:
    if not db.get(Role, payload.role_id) or not db.get(Resource, payload.resource_id):
        raise HTTPException(status_code=404, detail="Role or resource not found")

    exists = db.execute(
        select(RoleResource).where(
            RoleResource.role_id == payload.role_id,
            RoleResource.resource_id == payload.resource_id,
        )
    ).scalar_one_or_none()
    if exists:
        return {"status": "already_assigned"}

    mapping = RoleResource(**payload.model_dump())
    db.add(mapping)
    db.commit()
    return {"status": "assigned", "id": mapping.id}


@router.get("/mappings/overview")
def mapping_overview(db: Session = Depends(get_db), _user: dict = Depends(get_current_user)) -> dict:
    users = db.execute(select(func.count(UserAccount.id))).scalar_one()
    roles = db.execute(select(func.count(Role.id))).scalar_one()
    resources = db.execute(select(func.count(Resource.id))).scalar_one()
    user_roles = db.execute(select(func.count(UserRole.id))).scalar_one()
    role_resources = db.execute(select(func.count(RoleResource.id))).scalar_one()

    return {
        "users": users,
        "roles": roles,
        "resources": resources,
        "user_role_links": user_roles,
        "role_resource_links": role_resources,
    }


@router.post("/graph/sync")
def sync_graph(db: Session = Depends(get_db), _user: dict = Depends(require_roles({"admin"}))) -> dict:
    return Neo4jSync().sync(db)
