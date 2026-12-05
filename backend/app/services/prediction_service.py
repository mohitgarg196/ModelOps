import joblib
import pandas as pd
from sqlalchemy.orm import Session
from app.repositories.model_repository import get_active_model

def predict_one(db: Session, features: dict):
    model_record = get_active_model(db)
    if not model_record:
        raise ValueError("No active model. Train a model and activate it first.")
    missing = [name for name in model_record.feature_names if name not in features]
    if missing:
        raise ValueError(f"Missing required features: {', '.join(missing)}")
    frame = pd.DataFrame([{name: features[name] for name in model_record.feature_names}])
    model = joblib.load(model_record.artifact_path)
    prediction = model.predict(frame)[0]
    result = {"prediction": prediction.item() if hasattr(prediction, "item") else prediction,
              "model_version": model_record.version}
    if hasattr(model, "predict_proba"):
        result["probabilities"] = model.predict_proba(frame)[0].tolist()
    return result
