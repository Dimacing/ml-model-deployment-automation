import argparse
import json
import time
from pathlib import Path

import joblib
import numpy as np
import torch
from torch import nn

from scripts.utils.data_utils import apply_scaler, load_dataset
from scripts.utils.metrics_utils import classification_metrics
from scripts.utils.model_utils import load_model, load_model_payload


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Quantize a PyTorch model")
    parser.add_argument("--model-path", required=True)
    parser.add_argument("--scaler-path", required=True)
    parser.add_argument("--test-path", required=True)
    parser.add_argument("--out-dir", required=True)
    parser.add_argument("--sample-size", type=int, default=4096)
    return parser.parse_args()


def sigmoid(x: np.ndarray) -> np.ndarray:
    return 1.0 / (1.0 + np.exp(-x))


def measure_latency(model: nn.Module, features: np.ndarray) -> float:
    model.eval()
    tensor = torch.from_numpy(features)
    for _ in range(5):
        _ = model(tensor)

    start = time.perf_counter()
    _ = model(tensor)
    end = time.perf_counter()
    return (end - start) / len(features)


def main() -> None:
    args = parse_args()

    bundle = load_dataset(args.test_path)
    scaler = joblib.load(args.scaler_path)
    features = apply_scaler(scaler, bundle.features)
    labels = bundle.labels

    if args.sample_size < len(features):
        features = features[: args.sample_size]
        labels = labels[: args.sample_size]

    model = load_model(args.model_path, device="cpu")
    with torch.no_grad():
        logits = model(torch.from_numpy(features)).detach().numpy()
    base_probs = sigmoid(logits)
    base_metrics = classification_metrics(labels, base_probs)

    quantized = torch.quantization.quantize_dynamic(model, {nn.Linear}, dtype=torch.qint8)
    with torch.no_grad():
        q_logits = quantized(torch.from_numpy(features)).detach().numpy()
    quant_probs = sigmoid(q_logits)
    quant_metrics = classification_metrics(labels, quant_probs)

    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    quant_path = out_dir / "model_quantized.pt"
    payload = load_model_payload(args.model_path, device="cpu")
    torch.save({"state_dict": quantized.state_dict(), "config": payload["config"]}, quant_path)

    report = {
        "base_metrics": base_metrics,
        "quantized_metrics": quant_metrics,
        "base_latency_ms": measure_latency(model, features) * 1000.0,
        "quantized_latency_ms": measure_latency(quantized, features) * 1000.0,
        "base_size_bytes": Path(args.model_path).stat().st_size,
        "quantized_size_bytes": quant_path.stat().st_size,
    }

    (out_dir / "quantization_report.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
