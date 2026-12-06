import borrower_risk_ml
from borrower_risk_ml.config import PREDICTION_HORIZON_MONTHS


def test_package_imports():
    assert borrower_risk_ml.__version__


def test_horizon_is_three_months():
    assert PREDICTION_HORIZON_MONTHS == 3
