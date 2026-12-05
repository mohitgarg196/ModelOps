from sqlalchemy.orm import Session
from app.models import ModelVersion

def create_model_version(db: Session, model: ModelVersion) -> ModelVersion:
    db.add(model)
    db.commit()
    db.refresh(model)
    return model

def list_models(db: Session) -> list[ModelVersion]:
    return db.query(ModelVersion).order_by(ModelVersion.created_at.desc()).all()

def get_active_model(db: Session):
    return db.query(ModelVersion).filter(ModelVersion.is_active.is_(True)).first()

def activate_model(db: Session, model: ModelVersion):
    # Only one model should be active at a time in this simple registry.
    db.query(ModelVersion).update({ModelVersion.is_active: False})
    model.is_active = True
    db.commit()
    db.refresh(model)
    return model

def get_model(db: Session, model_id):
    return db.query(ModelVersion).filter(ModelVersion.id == model_id).first()
