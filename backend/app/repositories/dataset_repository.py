from sqlalchemy.orm import Session
from app.models import Dataset

def create_dataset(db: Session, dataset: Dataset) -> Dataset:
    db.add(dataset)
    db.commit()
    db.refresh(dataset)
    return dataset

def list_datasets(db: Session) -> list[Dataset]:
    return db.query(Dataset).order_by(Dataset.created_at.desc()).all()

def get_dataset(db: Session, dataset_id):
    return db.query(Dataset).filter(Dataset.id == dataset_id).first()

def delete_dataset(db: Session, dataset: Dataset) -> None:
    db.delete(dataset)
    db.commit()
