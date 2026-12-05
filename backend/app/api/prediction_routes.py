from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.schemas import PredictionRequest
from app.services.prediction_service import predict_one

router = APIRouter(prefix="/api/v1/predictions", tags=["Predictions"])

@router.post("")
def predict(request: PredictionRequest, db: Session = Depends(get_db)):
    try:
        return predict_one(db, request.features)
    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error))
