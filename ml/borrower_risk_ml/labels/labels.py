"""Build the default_3m target for each borrower snapshot (plan day 4)."""

import pandas as pd

from borrower_risk_ml.config import PREDICTION_HORIZON_MONTHS


def build_default_3m(
    snapshots: pd.DataFrame,
    default_events: pd.DataFrame,
    horizon_months: int = PREDICTION_HORIZON_MONTHS,
) -> pd.Series:
    """1 if a default event falls in (as_of_date, as_of_date + horizon], else 0."""
    raise NotImplementedError
