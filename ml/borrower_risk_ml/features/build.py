"""Assemble the full feature matrix and stamp it with FEATURE_VERSION (plan day 5)."""

import pandas as pd

FEATURE_VERSION = "v1"


def build_features(snapshots: pd.DataFrame, **sources: pd.DataFrame) -> pd.DataFrame:
    raise NotImplementedError
