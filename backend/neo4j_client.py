import os

from neo4j import GraphDatabase
from sqlalchemy import select
from sqlalchemy.orm import Session

from .models import Resource, Role, RoleResource, UserAccount, UserRole


class Neo4jSync:
    def __init__(self):
        self.uri = os.getenv("NEO4J_URI", "")
        self.username = os.getenv("NEO4J_USERNAME", "")
        self.password = os.getenv("NEO4J_PASSWORD", "")

    def enabled(self) -> bool:
        return bool(self.uri and self.username and self.password)

    def sync(self, db: Session) -> dict[str, str]:
        if not self.enabled():
            return {"status": "skipped", "reason": "Neo4j env vars not configured"}

        users = db.execute(select(UserAccount)).scalars().all()
        roles = db.execute(select(Role)).scalars().all()
        resources = db.execute(select(Resource)).scalars().all()
        user_roles = db.execute(select(UserRole)).scalars().all()
        role_resources = db.execute(select(RoleResource)).scalars().all()

        driver = GraphDatabase.driver(self.uri, auth=(self.username, self.password))
        try:
            with driver.session() as session:
                session.run("MATCH (n) DETACH DELETE n")

                for user in users:
                    session.run(
                        "MERGE (u:User {id: $id, username: $username, department: $department})",
                        id=user.id,
                        username=user.username,
                        department=user.department,
                    )

                for role in roles:
                    session.run(
                        "MERGE (r:Role {id: $id, name: $name, privileged: $privileged})",
                        id=role.id,
                        name=role.name,
                        privileged=role.is_privileged,
                    )

                for resource in resources:
                    session.run(
                        "MERGE (res:Resource {id: $id, name: $name, sensitivity: $sensitivity})",
                        id=resource.id,
                        name=resource.name,
                        sensitivity=resource.sensitivity,
                    )

                for mapping in user_roles:
                    session.run(
                        "MATCH (u:User {id: $user_id}), (r:Role {id: $role_id}) MERGE (u)-[:HAS_ROLE]->(r)",
                        user_id=mapping.user_id,
                        role_id=mapping.role_id,
                    )

                for mapping in role_resources:
                    session.run(
                        "MATCH (r:Role {id: $role_id}), (res:Resource {id: $resource_id}) MERGE (r)-[:CAN_ACCESS {level: $level}]->(res)",
                        role_id=mapping.role_id,
                        resource_id=mapping.resource_id,
                        level=mapping.access_level,
                    )
        finally:
            driver.close()

        return {"status": "synced", "users": str(len(users)), "roles": str(len(roles)), "resources": str(len(resources))}
