import argparse
import json
from pathlib import Path

import joblib
import numpy as np
import onnxruntime as ort
import torch

from scripts.utils.data_utils import apply_scaler, load_dataset
from scripts.utils.metrics_utils import classification_metrics
from scripts.utils.model_utils import load_model


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Validate ONNX conversion")
    parser.add_argument("--model-path", required=True)
    parser.add_argument("--onnx-path", required=True)
    parser.add_argument("--scaler-path", required=True)
    parser.add_argument("--test-path", required=True)
    parser.add_argument("--sample-size", type=int, default=2048)
    parser.add_argument("--out-path", default="reports/benchmarks/onnx_validation.json")
    return parser.parse_args()


def sigmoid(x: np.ndarray) -> np.ndarray:
    return 1.0 / (1.0 + np.exp(-x))


def main() -> None:
    args = parse_args()
    bundle = load_dataset(args.test_path)
    scaler = joblib.load(args.scaler_path)
    features = apply_scaler(scaler, bundle.features)

    if args.sample_size < len(features):
        features = features[: args.sample_size]
        labels = bundle.labels[: args.sample_size]
    else:
        labels = bundle.labels

    torch_model = load_model(args.model_path, device="cpu")
    with torch.no_grad():
        torch_logits = torch_model(torch.from_numpy(features)).detach().numpy()
    torch_probs = sigmoid(torch_logits)

    session = ort.InferenceSession(args.onnx_path, providers=["CPUExecutionProvider"])
    input_name = session.get_inputs()[0].name
    onnx_logits = session.run(None, {input_name: features})[0]
    if onnx_logits.ndim == 2 and onnx_logits.shape[1] == 1:
        onnx_logits = onnx_logits[:, 0]
    elif onnx_logits.ndim != 1:
        raise ValueError(f"Unexpected ONNX output shape: {onnx_logits.shape}")
    onnx_probs = sigmoid(onnx_logits)

    diff = np.abs(torch_probs - onnx_probs)

    report = {
        "max_abs_diff": float(diff.max()),
        "mean_abs_diff": float(diff.mean()),
        "torch_metrics": classification_metrics(labels, torch_probs),
        "onnx_metrics": classification_metrics(labels, onnx_probs),
    }

    out_path = Path(args.out_path)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
