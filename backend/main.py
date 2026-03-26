import os

from fastapi import Depends, FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from .database import Base, engine, get_db
from .models import LoginRequest, Role, TokenResponse, UserAccount
from .routes.anomalies import compute_anomalies, router as anomalies_router
from .routes.mappings import router as mappings_router
from .routes.reviews import router as reviews_router
from .routes.roles import router as roles_router
from .routes.users import router as users_router
from .security import authenticate_user, create_access_token, get_current_user

app = FastAPI(title="IAM Audit Tool", version="1.0.0")

origins = [
    origin.strip()
    for origin in os.getenv("BACKEND_CORS_ORIGINS", "http://localhost:5176").split(",")
    if origin.strip()
]
app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.on_event("startup")
def on_startup() -> None:
    Base.metadata.create_all(bind=engine)


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/auth/login", response_model=TokenResponse)
def login(payload: LoginRequest) -> TokenResponse:
    user = authenticate_user(payload.username, payload.password)
    if not user:
        raise HTTPException(status_code=401, detail="Invalid credentials")

    token = create_access_token({"sub": user["username"], "role": user["role"]})
    return TokenResponse(access_token=token)


@app.get("/dashboard")
def dashboard(db: Session = Depends(get_db), _user: dict = Depends(get_current_user)) -> dict:
    users_total = db.execute(select(func.count(UserAccount.id))).scalar_one()
    roles_total = db.execute(select(func.count(Role.id))).scalar_one()

    anomaly_data = compute_anomalies(db)

    return {
        "users_total": users_total,
        "roles_total": roles_total,
        "orphaned_accounts": len(anomaly_data["orphaned_accounts"]),
        "over_privileged_accounts": len(anomaly_data["over_privileged_accounts"]),
        "stale_access": len(anomaly_data["stale_access"]),
    }


app.include_router(users_router)
app.include_router(roles_router)
app.include_router(mappings_router)
app.include_router(anomalies_router)
app.include_router(reviews_router)
