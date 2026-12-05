from pathlib import Path
from uuid import uuid4
import pandas as pd
from sqlalchemy.orm import Session
from app.core.config import UPLOAD_DIR
from app.models import Dataset
from app.repositories import dataset_repository

MAX_FILE_BYTES = 20 * 1024 * 1024  # 20 MB learning-project limit

def inspect_csv(file_path: Path) -> dict:
    # Read the CSV once for a simple, understandable first version.
    frame = pd.read_csv(file_path)
    if frame.empty:
        raise ValueError("CSV must contain at least one data row")
    return {
        "rows": int(len(frame)),
        "columns_count": int(len(frame.columns)),
        "column_names": frame.columns.tolist(),
        "missing_values": int(frame.isnull().sum().sum()),
        "column_types": {name: str(dtype) for name, dtype in frame.dtypes.items()},
    }

def save_dataset(db: Session, uploaded_file, filename: str) -> Dataset:
    if not filename or Path(filename).suffix.lower() != ".csv":
        raise ValueError("Only CSV files are supported")

    dataset_id = uuid4()
    stored_filename = f"{dataset_id}.csv"
    destination = UPLOAD_DIR / stored_filename

    # Read in chunks so the upload stream does not need to be copied into memory.
    total = 0
    try:
        with destination.open("wb") as output:
            while chunk := uploaded_file.read(1024 * 1024):
                total += len(chunk)
                if total > MAX_FILE_BYTES:
                    raise ValueError("File exceeds the 20 MB upload limit")
                output.write(chunk)

        metadata = inspect_csv(destination)
        dataset = Dataset(
            id=dataset_id,
            filename=Path(filename).name,
            stored_filename=stored_filename,
            file_path=str(destination),
            status="uploaded",
            **metadata,
        )
        return dataset_repository.create_dataset(db, dataset)
    except Exception:
        # If parsing or database persistence fails, remove this upload.
        destination.unlink(missing_ok=True)
        db.rollback()
        raise
