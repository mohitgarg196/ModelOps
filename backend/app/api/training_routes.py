from uuid import UUID
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.repositories.dataset_repository import get_dataset
from app.repositories.model_repository import list_models, get_model, activate_model
from app.schemas import TrainingRequest, ModelOut
from app.services.training_service import train_model

router = APIRouter(prefix="/api/v1", tags=["Training and Models"])

@router.post("/training/{dataset_id}", response_model=ModelOut)
def train(dataset_id: UUID, request: TrainingRequest, db: Session = Depends(get_db)):
    dataset = get_dataset(db, dataset_id)
    if not dataset:
        raise HTTPException(status_code=404, detail="Dataset not found")
    try:
        return train_model(db, dataset, request.target_column, request.algorithm)
    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error))
    except Exception as error:
        raise HTTPException(status_code=500, detail="Training failed") from error

@router.get("/models", response_model=list[ModelOut])
def models(db: Session = Depends(get_db)):
    return list_models(db)

@router.post("/models/{model_id}/activate", response_model=ModelOut)
def activate(model_id: UUID, db: Session = Depends(get_db)):
    model = get_model(db, model_id)
    if not model:
        raise HTTPException(status_code=404, detail="Model not found")
    return activate_model(db, model)
