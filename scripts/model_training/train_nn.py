import argparse
import json
from pathlib import Path

import joblib
import numpy as np
import torch
from torch import nn
from torch.utils.data import DataLoader, TensorDataset

from scripts.utils.data_utils import apply_scaler, fit_scaler, load_dataset, save_feature_names
from scripts.utils.metrics_utils import classification_metrics
from scripts.utils.model_utils import ModelConfig, save_model, build_model


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Train a simple NN for credit scoring")
    parser.add_argument("--train-path", required=True)
    parser.add_argument("--test-path", required=True)
    parser.add_argument("--out-dir", required=True)
    parser.add_argument("--epochs", type=int, default=15)
    parser.add_argument("--batch-size", type=int, default=256)
    parser.add_argument("--lr", type=float, default=1e-3)
    parser.add_argument("--hidden-dims", type=str, default="64,32")
    parser.add_argument("--dropout", type=float, default=0.2)
    parser.add_argument("--seed", type=int, default=42)
    return parser.parse_args()


def set_seed(seed: int) -> None:
    np.random.seed(seed)
    torch.manual_seed(seed)
    torch.cuda.manual_seed_all(seed)


def train_loop(model: nn.Module, loader: DataLoader, optimizer: torch.optim.Optimizer, device: str) -> float:
    model.train()
    loss_fn = nn.BCEWithLogitsLoss()
    total_loss = 0.0
    for batch_x, batch_y in loader:
        batch_x = batch_x.to(device)
        batch_y = batch_y.to(device)
        optimizer.zero_grad()
        logits = model(batch_x)
        loss = loss_fn(logits, batch_y)
        loss.backward()
        optimizer.step()
        total_loss += loss.item() * batch_x.size(0)
    return total_loss / len(loader.dataset)


def evaluate(model: nn.Module, features: np.ndarray, labels: np.ndarray, device: str) -> dict:
    model.eval()
    with torch.no_grad():
        logits = model(torch.from_numpy(features).to(device)).cpu().numpy()
    probs = 1.0 / (1.0 + np.exp(-logits))
    return classification_metrics(labels, probs)


def main() -> None:
    args = parse_args()
    set_seed(args.seed)

    train_bundle = load_dataset(args.train_path)
    test_bundle = load_dataset(args.test_path)

    scaler = fit_scaler(train_bundle.features)
    train_features = apply_scaler(scaler, train_bundle.features)
    test_features = apply_scaler(scaler, test_bundle.features)

    device = "cuda" if torch.cuda.is_available() else "cpu"

    hidden_dims = [int(x) for x in args.hidden_dims.split(",") if x.strip()]
    config = ModelConfig(
        input_dim=train_features.shape[1],
        hidden_dims=hidden_dims,
        dropout=args.dropout,
    )

    model = build_model(config).to(device)
    optimizer = torch.optim.Adam(model.parameters(), lr=args.lr)

    dataset = TensorDataset(
        torch.from_numpy(train_features),
        torch.from_numpy(train_bundle.labels.astype(np.float32)),
    )
    loader = DataLoader(dataset, batch_size=args.batch_size, shuffle=True)

    for epoch in range(1, args.epochs + 1):
        loss = train_loop(model, loader, optimizer, device)
        if epoch == 1 or epoch == args.epochs:
            print(f"Epoch {epoch} loss={loss:.4f}")

    metrics = evaluate(model, test_features, test_bundle.labels, device)
    print("Test metrics:", metrics)

    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    model_path = out_dir / "model.pt"
    scaler_path = out_dir / "scaler.pkl"
    feature_path = out_dir / "features.json"

    save_model(str(model_path), model, config)
    joblib.dump(scaler, scaler_path)
    save_feature_names(str(feature_path), train_bundle.feature_names)

    metadata = {
        "model_path": str(model_path),
        "scaler_path": str(scaler_path),
        "feature_path": str(feature_path),
        "metrics": metrics,
        "params": {
            "epochs": args.epochs,
            "batch_size": args.batch_size,
            "lr": args.lr,
            "hidden_dims": hidden_dims,
            "dropout": args.dropout,
        },
    }

    (out_dir / "train_metrics.json").write_text(json.dumps(metadata, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()
