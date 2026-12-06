"""Rating features: current rating, notches, downgrades, outlook (plan day 5)."""

import pandas as pd


def build(snapshots: pd.DataFrame, **sources: pd.DataFrame) -> pd.DataFrame:
    raise NotImplementedError
