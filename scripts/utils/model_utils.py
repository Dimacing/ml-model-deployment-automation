from dataclasses import dataclass
from typing import List

import torch
from torch import nn


@dataclass
class ModelConfig:
    input_dim: int
    hidden_dims: List[int]
    dropout: float


class MLP(nn.Module):
    def __init__(self, input_dim: int, hidden_dims: List[int], dropout: float) -> None:
        super().__init__()
        layers = []
        prev = input_dim
        for hidden in hidden_dims:
            layers.append(nn.Linear(prev, hidden))
            layers.append(nn.ReLU())
            layers.append(nn.Dropout(dropout))
            prev = hidden
        layers.append(nn.Linear(prev, 1))
        self.net = nn.Sequential(*layers)

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        return self.net(x).squeeze(-1)


def build_model(config: ModelConfig) -> MLP:
    return MLP(config.input_dim, config.hidden_dims, config.dropout)


def save_model(path: str, model: nn.Module, config: ModelConfig) -> None:
    payload = {
        "state_dict": model.state_dict(),
        "config": {
            "input_dim": config.input_dim,
            "hidden_dims": config.hidden_dims,
            "dropout": config.dropout,
        },
    }
    torch.save(payload, path)


def load_model_payload(path: str, device: str = "cpu") -> dict:
    return torch.load(path, map_location=device)  # nosec B614 - trusted model artifacts


def load_model(path: str, device: str = "cpu") -> MLP:
    payload = load_model_payload(path, device=device)
    cfg = payload["config"]
    config = ModelConfig(
        input_dim=int(cfg["input_dim"]),
        hidden_dims=[int(x) for x in cfg["hidden_dims"]],
        dropout=float(cfg["dropout"]),
    )
    model = build_model(config).to(device)
    model.load_state_dict(payload["state_dict"])
    model.eval()
    return model
