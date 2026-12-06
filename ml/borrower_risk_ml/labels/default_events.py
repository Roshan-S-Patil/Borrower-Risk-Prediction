"""Business-approved default-event logic (see configs/default_definition.yaml) (plan day 2)."""

import pandas as pd


def identify_default_events(events: pd.DataFrame, ratings: pd.DataFrame) -> pd.DataFrame:
    """Return one row per qualifying default event: borrower_id, default_date, event_type."""
    raise NotImplementedError
