"""Expert/rule-based risk score and thresholds (see configs/scorecard.yaml) (plan day 7)."""

import pandas as pd


def score(features: pd.DataFrame, config: dict) -> pd.Series:
    raise NotImplementedError


def risk_band(scores: pd.Series, thresholds: dict) -> pd.Series:
    raise NotImplementedError
