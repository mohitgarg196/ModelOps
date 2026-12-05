from datetime import datetime
from uuid import UUID
from pydantic import BaseModel, ConfigDict

class DatasetOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: UUID
    filename: str
    rows: int
    columns_count: int
    column_names: list
    missing_values: int
    column_types: dict
    status: str
    created_at: datetime

class TrainingRequest(BaseModel):
    target_column: str
    algorithm: str = "random_forest"

class PredictionRequest(BaseModel):
    features: dict[str, float]

class ModelOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: UUID
    dataset_id: UUID
    version: str
    target_column: str
    algorithm: str
    accuracy: float
    precision: float
    recall: float
    f1_score: float
    feature_names: list
    is_active: bool
    created_at: datetime
