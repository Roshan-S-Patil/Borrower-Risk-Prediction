"""MLflow experiment tracking and model registry helpers (plan day 8)."""

import mlflow

from borrower_risk_ml.config import MLFLOW_EXPERIMENT_NAME, MLFLOW_TRACKING_URI


def init_tracking(experiment: str = MLFLOW_EXPERIMENT_NAME) -> None:
    mlflow.set_tracking_uri(MLFLOW_TRACKING_URI)
    mlflow.set_experiment(experiment)
