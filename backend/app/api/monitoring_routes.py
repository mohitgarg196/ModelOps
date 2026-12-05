from uuid import UUID
from fastapi import APIRouter, Depends, File, HTTPException, UploadFile
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.repositories.dataset_repository import get_dataset
from app.services.monitoring_service import create_drift_report
import tempfile
from pathlib import Path

router = APIRouter(prefix="/api/v1/monitoring", tags=["Monitoring"])

@router.post("/drift/{dataset_id}")
def drift(dataset_id: UUID, current_file: UploadFile = File(...), db: Session = Depends(get_db)):
    reference = get_dataset(db, dataset_id)
    if not reference:
        raise HTTPException(status_code=404, detail="Reference dataset not found")
    # Store the temporary comparison file outside the permanent uploads folder.
    temp_path = None
    try:
        suffix = Path(current_file.filename or "data.csv").suffix.lower()
        if suffix != ".csv":
            raise HTTPException(status_code=400, detail="Only CSV files are supported")
        with tempfile.NamedTemporaryFile(delete=False, suffix=".csv") as temp:
            temp_path = temp.name
            while chunk := current_file.file.read(1024 * 1024):
                temp.write(chunk)
        return create_drift_report(reference.file_path, temp_path)
    finally:
        current_file.file.close()
        if temp_path:
            Path(temp_path).unlink(missing_ok=True)
