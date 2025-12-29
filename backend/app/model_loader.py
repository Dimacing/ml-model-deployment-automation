import json
import math
from pathlib import Path
from typing import Dict, List

import joblib
import numpy as np
import onnxruntime as ort


def sigmoid(x: np.ndarray) -> np.ndarray:
    return 1.0 / (1.0 + np.exp(-x))


def load_feature_names(path: str) -> List[str]:
    return json.loads(Path(path).read_text(encoding="utf-8"))


class OnnxScoringModel:
    def __init__(self, model_path: str, scaler_path: str, feature_path: str) -> None:
        self.model_path = model_path
        self.scaler_path = scaler_path
        self.feature_path = feature_path
        self.session = ort.InferenceSession(self.model_path, providers=["CPUExecutionProvider"])
        self.input_name = self.session.get_inputs()[0].name
        self.scaler = joblib.load(self.scaler_path)
        self.feature_names = load_feature_names(self.feature_path)

    def _to_array(self, features: Dict[str, float]) -> np.ndarray:
        ordered = [features[name] for name in self.feature_names]
        return np.array([ordered], dtype=np.float32)

    def predict(self, features: Dict[str, float]) -> Dict[str, float]:
        values = self._to_array(features)
        scaled = self.scaler.transform(values).astype(np.float32)
        logits = self.session.run(None, {self.input_name: scaled})[0].squeeze()
        prob = float(sigmoid(logits))
        label = int(prob >= 0.5)
        if math.isnan(prob):
            raise ValueError("Model produced NaN probability")
        return {"probability": prob, "label": label}
