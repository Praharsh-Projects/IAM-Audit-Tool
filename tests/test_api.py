import os
from pathlib import Path

os.environ["DATABASE_URL"] = "sqlite:///./test_iam.db"
os.environ["JWT_SECRET_KEY"] = "test-secret"
os.environ["NEO4J_URI"] = ""

from fastapi.testclient import TestClient

from backend.database import Base, engine
from backend.main import app

client = TestClient(app)


def auth_headers() -> dict[str, str]:
    response = client.post("/auth/login", json={"username": "admin", "password": "admin123"})
    assert response.status_code == 200
    token = response.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


def setup_module() -> None:
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)


def teardown_module() -> None:
    Base.metadata.drop_all(bind=engine)
    db_file = Path("test_iam.db")
    if db_file.exists():
        db_file.unlink()


def test_registry_and_anomaly_flow() -> None:
    headers = auth_headers()

    role = client.post("/roles", headers=headers, json={"name": "Analyst", "description": "SOC Analyst", "is_privileged": False})
    assert role.status_code == 200
    role_id = role.json()["id"]

    resource = client.post("/resources", headers=headers, json={"name": "SIEM", "resource_type": "application", "sensitivity": "confidential"})
    assert resource.status_code == 200
    resource_id = resource.json()["id"]

    user = client.post("/users", headers=headers, json={"username": "alice", "email": "alice@example.com", "department": "SOC", "access_level": "standard", "status": "active"})
    assert user.status_code == 200
    user_id = user.json()["id"]

    assign_one = client.post("/mappings/user-role", headers=headers, json={"user_id": user_id, "role_id": role_id})
    assert assign_one.status_code == 200

    assign_two = client.post("/mappings/role-resource", headers=headers, json={"role_id": role_id, "resource_id": resource_id, "access_level": "read"})
    assert assign_two.status_code == 200

    anomalies = client.get("/anomalies", headers=headers)
    assert anomalies.status_code == 200
    body = anomalies.json()
    assert body["roles_without_users"] == []


def test_review_and_report() -> None:
    headers = auth_headers()

    user = client.post("/users", headers=headers, json={"username": "bob", "email": "bob@example.com", "department": "Finance", "access_level": "standard", "status": "active"})
    assert user.status_code == 200
    user_id = user.json()["id"]

    review = client.post("/reviews", headers=headers, json={"user_id": user_id, "status": "flag", "notes": "Needs manager approval"})
    assert review.status_code == 200

    report = client.get("/reports/access-review.pdf", headers=headers)
    assert report.status_code == 200
    assert report.headers["content-type"] == "application/pdf"
