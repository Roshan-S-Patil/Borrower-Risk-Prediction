"""SHAP-based top three reasons for each prediction (plan day 11)."""

import pandas as pd


def top_reasons(model, X: pd.DataFrame, k: int = 3) -> pd.DataFrame:
    """Return borrower-level top-k features with SHAP value and readable text."""
    raise NotImplementedError
