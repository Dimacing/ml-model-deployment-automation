import argparse
from pathlib import Path

import torch

from scripts.utils.model_utils import load_model


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Export PyTorch model to ONNX")
    parser.add_argument("--model-path", required=True)
    parser.add_argument("--scaler-path", required=False)
    parser.add_argument("--out-path", required=True)
    parser.add_argument("--opset", type=int, default=17)
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    if args.scaler_path and not Path(args.scaler_path).exists():
        raise FileNotFoundError(f"Scaler not found: {args.scaler_path}")
    model = load_model(args.model_path, device="cpu")

    input_dim = next(model.parameters()).shape[1]
    dummy = torch.randn(1, input_dim, dtype=torch.float32)

    out_path = Path(args.out_path)
    out_path.parent.mkdir(parents=True, exist_ok=True)

    torch.onnx.export(
        model,
        dummy,
        out_path.as_posix(),
        input_names=["input"],
        output_names=["logits"],
        dynamic_axes={"input": {0: "batch"}, "logits": {0: "batch"}},
        opset_version=args.opset,
    )

    print(f"ONNX saved to {out_path}")


if __name__ == "__main__":
    main()
