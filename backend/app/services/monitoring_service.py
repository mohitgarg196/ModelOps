import pandas as pd

def create_drift_report(reference_path: str, current_path: str) -> dict:
    """Compare basic numeric summaries; intentionally transparent for learning.

    Evidently is an optional dependency for richer reports. This simple baseline
    works offline and makes the meaning of drift easy to inspect.
    """
    reference = pd.read_csv(reference_path)
    current = pd.read_csv(current_path)
    common = [c for c in reference.columns if c in current.columns]
    results = {}
    for column in common:
        if pd.api.types.is_numeric_dtype(reference[column]) and pd.api.types.is_numeric_dtype(current[column]):
            old_mean = float(reference[column].mean())
            new_mean = float(current[column].mean())
            # Relative mean shift is a basic warning signal, not a statistical test.
            denominator = abs(old_mean) if old_mean else 1.0
            shift = abs(new_mean - old_mean) / denominator
            results[column] = {
                "reference_mean": old_mean,
                "current_mean": new_mean,
                "relative_mean_shift": shift,
                "possible_drift": shift > 0.20,
            }
    return {
        "method": "numeric mean-shift screening (simple baseline)",
        "columns_checked": len(results),
        "possible_drift_columns": [c for c, value in results.items() if value["possible_drift"]],
        "details": results,
        "note": "This is a screening heuristic, not a formal statistical drift test.",
    }
