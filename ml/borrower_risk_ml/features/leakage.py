"""Leakage checks: no feature may use data dated after as_of_date (plan day 6)."""

import pandas as pd


def assert_no_lookahead(features: pd.DataFrame, source_dates: pd.DataFrame) -> None:
    raise NotImplementedError
