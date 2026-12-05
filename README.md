# ModelOps — Insurance Fraud Detection Lifecycle Platform

A deliberately simple, commented end-to-end MLOps portfolio project.

## What it includes
- CSV dataset upload, profiling and metadata persistence (PostgreSQL)
- Dataset listing and deletion
- Scikit-learn fraud model training and evaluation
- MLflow experiment tracking
- Simple model registry (database-backed versions and active version)
- Prediction API for one record and CSV batch
- Evidently-based data drift report (optional dependency with a simple fallback)
- React + TypeScript dashboard
- Docker Compose for PostgreSQL and MLflow
- Basic tests and sample fraud dataset

## Architecture
React dashboard -> FastAPI routes -> service layer -> repository/SQLAlchemy -> PostgreSQL
Training service -> scikit-learn pipeline -> local model artifacts + MLflow
Prediction API -> active model artifact
Monitoring service -> Evidently (when installed)

This is a learning/portfolio implementation, not a production-certified fraud system.
Do not use it to make real insurance decisions without domain validation, security review,
privacy controls, model governance, and fairness testing.

## Quick start

### 1. Start infrastructure
From the project root:
```bash
docker compose up -d postgres mlflow
```

### 2. Backend
```bash
cd backend
python -m venv .venv
# macOS/Linux:
source .venv/bin/activate
# Windows PowerShell:
# .venv\\Scripts\\Activate.ps1
pip install -r requirements.txt
cp .env.example .env
alembic upgrade head
uvicorn app.main:app --reload
```
API docs: http://localhost:8000/docs

If you already run PostgreSQL locally on port 5432, Compose exposes its database on host port 5433.
The backend `.env` is configured for that port.

### 3. Frontend
In another terminal:
```bash
cd frontend
npm install
npm run dev
```
Open http://localhost:5173

### 4. Try the project
- Upload `sample_data/fraud_transactions.csv` in the dashboard.
- Go to Training and train using `is_fraud` as the target.
- Open Models to see registered model versions.
- Use the prediction form or `/docs` to predict.

## Useful API endpoints
- `POST /api/v1/datasets/upload`
- `GET /api/v1/datasets`
- `GET /api/v1/datasets/{dataset_id}`
- `DELETE /api/v1/datasets/{dataset_id}`
- `POST /api/v1/training/{dataset_id}`
- `GET /api/v1/models`
- `POST /api/v1/predictions`
- `POST /api/v1/monitoring/drift/{dataset_id}`

## Notes
- Database tables are created through Alembic migrations.
- Uploaded CSVs and model files are stored under `backend/storage/`.
- MLflow tracking data is stored in the `mlflow_data` Docker volume.
- Model versions are intentionally simple: a database row points to a local artifact file.
- For a real deployment, move artifacts to S3, use authentication/authorization, add background
  jobs, enforce upload limits, and introduce a proper approval workflow.
