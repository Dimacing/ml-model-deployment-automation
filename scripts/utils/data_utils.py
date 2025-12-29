import json
from dataclasses import dataclass
from pathlib import Path
from typing import List, Tuple

import numpy as np
import pandas as pd
from sklearn.preprocessing import StandardScaler

TARGET_COLUMN = "default.payment.next.month"


@dataclass
class DatasetBundle:
    features: np.ndarray
    labels: np.ndarray
    feature_names: List[str]


def load_dataset(path: str, target_col: str = TARGET_COLUMN) -> DatasetBundle:
    df = pd.read_csv(path)
    if target_col not in df.columns:
        raise ValueError(f"Target column not found: {target_col}")

    labels = df[target_col].astype(int).to_numpy()
    feature_df = df.drop(columns=[target_col])
    features = feature_df.to_numpy(dtype=np.float32)
    return DatasetBundle(features=features, labels=labels, feature_names=feature_df.columns.tolist())


def fit_scaler(features: np.ndarray) -> StandardScaler:
    scaler = StandardScaler()
    scaler.fit(features)
    return scaler


def apply_scaler(scaler: StandardScaler, features: np.ndarray) -> np.ndarray:
    return scaler.transform(features).astype(np.float32)


def save_feature_names(path: str, feature_names: List[str]) -> None:
    Path(path).write_text(json.dumps(feature_names, indent=2), encoding="utf-8")


def load_feature_names(path: str) -> List[str]:
    return json.loads(Path(path).read_text(encoding="utf-8"))
