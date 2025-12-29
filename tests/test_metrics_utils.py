import numpy as np

from scripts.utils.metrics_utils import classification_metrics


def test_classification_metrics():
    y_true = np.array([0, 1, 1, 0])
    y_prob = np.array([0.1, 0.9, 0.8, 0.2])
    metrics = classification_metrics(y_true, y_prob)

    assert metrics["accuracy"] == 1.0
    assert metrics["roc_auc"] == 1.0
    assert metrics["f1"] == 1.0
