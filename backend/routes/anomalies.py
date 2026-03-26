from datetime import datetime, timedelta, timezone

from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.orm import Session

from ..database import get_db
from ..models import Role, RoleResource, UserAccount, UserRole
from ..security import get_current_user

router = APIRouter(prefix="", tags=["anomalies"])


def compute_anomalies(db: Session) -> dict:
    users = db.execute(select(UserAccount)).scalars().all()
    roles = db.execute(select(Role)).scalars().all()
    user_roles = db.execute(select(UserRole)).scalars().all()
    role_resources = db.execute(select(RoleResource)).scalars().all()

    user_to_roles: dict[int, list[int]] = {}
    role_to_users: dict[int, list[int]] = {}
    role_to_resources: dict[int, list[int]] = {}

    for mapping in user_roles:
        user_to_roles.setdefault(mapping.user_id, []).append(mapping.role_id)
        role_to_users.setdefault(mapping.role_id, []).append(mapping.user_id)

    for mapping in role_resources:
        role_to_resources.setdefault(mapping.role_id, []).append(mapping.resource_id)

    orphaned_accounts = [
        {
            "user_id": user.id,
            "username": user.username,
            "reason": "No assigned role",
        }
        for user in users
        if user.id not in user_to_roles
    ]

    roles_without_users = [
        {
            "role_id": role.id,
            "role": role.name,
            "reason": "No active users assigned",
        }
        for role in roles
        if role.id not in role_to_users
    ]

    over_privileged_accounts = []
    role_by_id = {role.id: role for role in roles}
    user_by_id = {user.id: user for user in users}
    for user_id, role_ids in user_to_roles.items():
        resource_count = sum(len(role_to_resources.get(role_id, [])) for role_id in role_ids)
        privileged = any(role_by_id.get(role_id) and role_by_id[role_id].is_privileged for role_id in role_ids)

        if privileged or resource_count > 5:
            over_privileged_accounts.append(
                {
                    "user_id": user_id,
                    "username": user_by_id[user_id].username,
                    "resource_count": resource_count,
                    "privileged_role": privileged,
                }
            )

    stale_cutoff = datetime.now(timezone.utc) - timedelta(days=90)
    stale_access = []
    for user in users:
        if user.status != "active":
            continue
        if user.last_login_at is None or user.last_login_at.replace(tzinfo=timezone.utc) < stale_cutoff:
            stale_access.append(
                {
                    "user_id": user.id,
                    "username": user.username,
                    "last_login_at": user.last_login_at.isoformat() if user.last_login_at else None,
                }
            )

    return {
        "orphaned_accounts": orphaned_accounts,
        "roles_without_users": roles_without_users,
        "over_privileged_accounts": over_privileged_accounts,
        "stale_access": stale_access,
    }


@router.get("/anomalies")
def anomalies(db: Session = Depends(get_db), _user: dict = Depends(get_current_user)) -> dict:
    return compute_anomalies(db)
