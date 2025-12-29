import argparse
import json
import platform
import time
from pathlib import Path

import joblib
import numpy as np
import onnxruntime as ort
import psutil
import torch

from scripts.utils.data_utils import apply_scaler, load_dataset
from scripts.utils.model_utils import load_model


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Benchmark PyTorch vs ONNX")
    parser.add_argument("--model-path", required=True)
    parser.add_argument("--onnx-path", required=True)
    parser.add_argument("--quantized-path", required=False)
    parser.add_argument("--test-path", required=True)
    parser.add_argument("--scaler-path", default="models/scaler.pkl")
    parser.add_argument("--batch-size", type=int, default=512)
    parser.add_argument("--num-samples", type=int, default=8192)
    parser.add_argument("--device", default="cpu", choices=["cpu", "cuda"])
    parser.add_argument("--out-path", required=True)
    parser.add_argument("--instance-type", default="local")
    return parser.parse_args()


def _bench_torch(model, features, batch_size: int, device: str) -> dict:
    tensor = torch.from_numpy(features).to(device)
    model.eval()
    with torch.no_grad():
        for _ in range(5):
            _ = model(tensor)

        start = time.perf_counter()
        for i in range(0, len(features), batch_size):
            _ = model(tensor[i : i + batch_size])
        end = time.perf_counter()

    elapsed = end - start
    per_sample = elapsed / len(features)
    return {"latency_ms": per_sample * 1000.0, "throughput_rps": len(features) / elapsed}


def _bench_onnx(session, features, batch_size: int) -> dict:
    input_name = session.get_inputs()[0].name
    for _ in range(5):
        _ = session.run(None, {input_name: features[:batch_size]})

    start = time.perf_counter()
    for i in range(0, len(features), batch_size):
        _ = session.run(None, {input_name: features[i : i + batch_size]})
    end = time.perf_counter()

    elapsed = end - start
    per_sample = elapsed / len(features)
    return {"latency_ms": per_sample * 1000.0, "throughput_rps": len(features) / elapsed}


def main() -> None:
    args = parse_args()

    device = args.device
    if device == "cuda" and not torch.cuda.is_available():
        device = "cpu"

    bundle = load_dataset(args.test_path)
    scaler = joblib.load(args.scaler_path)
    features = apply_scaler(scaler, bundle.features)
    features = features[: args.num_samples]

    model = load_model(args.model_path, device=device)
    base_bench = _bench_torch(model, features, args.batch_size, device)

    quant_bench = None
    try:
        cpu_model = load_model(args.model_path, device="cpu")
        quantized = torch.quantization.quantize_dynamic(cpu_model, {torch.nn.Linear}, dtype=torch.qint8)
        quant_bench = _bench_torch(quantized, features, args.batch_size, "cpu")
    except Exception as exc:
        quant_bench = {"error": str(exc)}

    session = ort.InferenceSession(args.onnx_path, providers=["CPUExecutionProvider"])
    onnx_bench = _bench_onnx(session, features, args.batch_size)

    report = {
        "instance_type": args.instance_type,
        "device_used": device,
        "batch_size": args.batch_size,
        "num_samples": len(features),
        "system": {
            "platform": platform.platform(),
            "cpu": platform.processor(),
            "cpu_cores": psutil.cpu_count(logical=True),
            "memory_gb": round(psutil.virtual_memory().total / 1024**3, 2),
        },
        "torch": base_bench,
        "quantized": quant_bench,
        "onnx": onnx_bench,
    }

    out_path = Path(args.out_path)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
