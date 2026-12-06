"""Point-in-time borrower snapshots that use only data available on the observation date (plan day 3)."""

import pandas as pd


def build_snapshot_grid(borrowers: pd.DataFrame, start: str, end: str, freq: str = "MS") -> pd.DataFrame:
    """One row per (borrower_id, as_of_date) for active borrowers."""
    raise NotImplementedError


def as_of_join(snapshots: pd.DataFrame, source: pd.DataFrame, date_col: str) -> pd.DataFrame:
    """Attach the latest source row with date_col <= as_of_date (no look-ahead)."""
    raise NotImplementedError
