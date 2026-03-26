# IAM Audit Tool

IAM Audit Tool is a lightweight Identity and Access Management governance platform built with FastAPI, React, PostgreSQL-ready storage, and optional Neo4j graph synchronization. It maps user-role-resource relationships, flags access anomalies, supports review workflow decisions, and exports audit-ready PDF reports.

## Architecture

```mermaid
flowchart TD
  A[User Role Resource Registry] --> B[Access Mapping Layer]
  B --> C[Anomaly Detection Engine]
  B --> D[Access Review Workflow]
  D --> E[Audit Log]
  D --> F[PDF Audit Report]
  B --> G[Neo4j Graph Sync]
  C --> H[Dashboard]
```

## Core Features

- User onboarding with department and access-level metadata
- Role and resource registry with least-privilege mapping
- User-role and role-resource assignment APIs
- Anomaly detection for orphaned, stale, and over-privileged access
- Access review workflow (certify/flag/revoke)
- Audit log timeline and PDF report export
- JWT-based authentication with RBAC (`admin`, `reviewer`)
- Optional Neo4j sync endpoint for graph analytics

## Quick Start

```bash
cp .env.example .env
docker compose up --build
```

- Backend: `http://localhost:8003`
- Frontend: `http://localhost:5176`
- Neo4j Browser: `http://localhost:7475`

## Demo Credentials

- `admin / admin123`
- `reviewer / review123`

## API Endpoints

- `POST /auth/login`
- `GET/POST /users`
- `GET/POST /roles`
- `GET/POST /resources`
- `POST /mappings/user-role`
- `POST /mappings/role-resource`
- `GET /anomalies`
- `GET/POST /reviews`
- `GET /audit-logs`
- `GET /reports/access-review.pdf`
- `POST /graph/sync`

## Testing

```bash
python3.12 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cd tests && PYTHONPATH=.. pytest -q
```

