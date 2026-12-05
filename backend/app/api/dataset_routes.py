from pathlib import Path
from uuid import UUID
from fastapi import APIRouter, Depends, File, HTTPException, UploadFile
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.core.config import UPLOAD_DIR
from app.repositories.dataset_repository import list_datasets, get_dataset, delete_dataset
from app.schemas import DatasetOut
from app.services.dataset_service import save_dataset

router = APIRouter(prefix="/api/v1/datasets", tags=["Datasets"])

@router.post("/upload", response_model=DatasetOut)
def upload_dataset(file: UploadFile = File(...), db: Session = Depends(get_db)):
    try:
        return save_dataset(db, file.file, file.filename or "")
    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error))
    except Exception as error:
        raise HTTPException(status_code=500, detail="Could not save dataset") from error
    finally:
        file.file.close()

@router.get("", response_model=list[DatasetOut])
def get_datasets(db: Session = Depends(get_db)):
    return list_datasets(db)

@router.get("/{dataset_id}", response_model=DatasetOut)
def get_dataset_by_id(dataset_id: UUID, db: Session = Depends(get_db)):
    dataset = get_dataset(db, dataset_id)
    if not dataset:
        raise HTTPException(status_code=404, detail="Dataset not found")
    return dataset

@router.delete("/{dataset_id}")
def remove_dataset(dataset_id: UUID, db: Session = Depends(get_db)):
    dataset = get_dataset(db, dataset_id)
    if not dataset:
        raise HTTPException(status_code=404, detail="Dataset not found")
    Path(dataset.file_path).unlink(missing_ok=True)
    delete_dataset(db, dataset)
    return {"message": "Dataset deleted"}
