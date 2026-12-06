"""Reconcile derived default events against historical records (plan day 3)."""

import pandas as pd


def reconcile(derived: pd.DataFrame, historical: pd.DataFrame) -> pd.DataFrame:
    """Return a reconciliation report: matched, missing and extra events."""
    raise NotImplementedError
