import io
import pandas as pd
import pytest
from app.services.dataset_service import inspect_csv

def test_inspect_csv(tmp_path):
    path = tmp_path / "small.csv"
    path.write_text("age,is_fraud\n21,0\n45,1\n")
    result = inspect_csv(path)
    assert result["rows"] == 2
    assert result["columns_count"] == 2
    assert result["column_names"] == ["age", "is_fraud"]
