from datetime import datetime
from pathlib import Path
from uuid import uuid4
import json
import joblib
import mlflow
import mlflow.sklearn
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sqlalchemy.orm import Session

from app.core.config import MODEL_DIR, MLFLOW_TRACKING_URI
from app.models import Dataset, ModelVersion
from app.repositories.model_repository import create_model_version

def train_model(db: Session, dataset: Dataset, target_column: str, algorithm: str):
    frame = pd.read_csv(dataset.file_path)
    if target_column not in frame.columns:
        raise ValueError(f"Target column '{target_column}' does not exist")
    if frame[target_column].nunique() < 2:
        raise ValueError("Target column must contain at least two classes")

    # Separate features from the value the model is learning to predict.
    X = frame.drop(columns=[target_column])
    y = frame[target_column]
    if X.empty:
        raise ValueError("Dataset needs at least one feature column")

    numeric = X.select_dtypes(include=["number"]).columns.tolist()
    categorical = X.select_dtypes(exclude=["number"]).columns.tolist()
    transformers = []
    if numeric:
        numeric_pipe = Pipeline([
            ("imputer", SimpleImputer(strategy="median")),
            ("scaler", StandardScaler()),
        ])
        transformers.append(("numeric", numeric_pipe, numeric))
    if categorical:
        categorical_pipe = Pipeline([
            ("imputer", SimpleImputer(strategy="most_frequent")),
            ("onehot", OneHotEncoder(handle_unknown="ignore")),
        ])
        transformers.append(("categorical", categorical_pipe, categorical))
    preprocessing = ColumnTransformer(transformers)

    if algorithm == "random_forest":
        classifier = RandomForestClassifier(n_estimators=100, random_state=42, class_weight="balanced")
    elif algorithm == "logistic_regression":
        classifier = LogisticRegression(max_iter=1000, class_weight="balanced")
    else:
        raise ValueError("Supported algorithms: random_forest, logistic_regression")

    pipeline = Pipeline([("preprocessing", preprocessing), ("classifier", classifier)])
    stratify = y if y.value_counts().min() >= 2 else None
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=stratify
    )
    pipeline.fit(X_train, y_train)
    predictions = pipeline.predict(X_test)

    # Zero-division handling keeps metrics defined for imbalanced demo data.
    metrics = {
        "accuracy": float(accuracy_score(y_test, predictions)),
        "precision": float(precision_score(y_test, predictions, average="weighted", zero_division=0)),
        "recall": float(recall_score(y_test, predictions, average="weighted", zero_division=0)),
        "f1_score": float(f1_score(y_test, predictions, average="weighted", zero_division=0)),
    }

    version = "model-" + datetime.utcnow().strftime("%Y%m%d-%H%M%S") + "-" + uuid4().hex[:6]
    artifact = MODEL_DIR / f"{version}.joblib"
    joblib.dump(pipeline, artifact)

    # MLflow tracks parameters and metrics. The local artifact remains usable
    # even when MLflow is temporarily unavailable.
    mlflow.set_tracking_uri(MLFLOW_TRACKING_URI)
    try:
        with mlflow.start_run(run_name=version):
            mlflow.log_param("algorithm", algorithm)
            mlflow.log_param("target_column", target_column)
            mlflow.log_param("dataset_id", str(dataset.id))
            mlflow.log_metrics(metrics)
            mlflow.sklearn.log_model(pipeline, artifact_path="model")
    except Exception:
        # Training should not be lost just because the tracking server is down.
        pass

    record = ModelVersion(
        dataset_id=dataset.id,
        version=version,
        target_column=target_column,
        algorithm=algorithm,
        artifact_path=str(artifact),
        feature_names=X.columns.tolist(),
        **metrics,
    )
    return create_model_version(db, record)
