import logging
import os
import time
from typing import Dict

from fastapi import FastAPI, HTTPException
from prometheus_client import Counter, Histogram, generate_latest
from prometheus_client.exposition import CONTENT_TYPE_LATEST
from starlette.responses import Response

from backend.app.model_loader import OnnxScoringModel
from backend.app.schemas import CreditRequest, PredictionResponse

LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")
logging.basicConfig(level=LOG_LEVEL)
logger = logging.getLogger("credit_scoring_api")

MODEL_PATH = os.getenv("MODEL_PATH", "/app/models/model.onnx")
SCALER_PATH = os.getenv("SCALER_PATH", "/app/models/scaler.pkl")
FEATURES_PATH = os.getenv("FEATURES_PATH", "/app/models/features.json")

REQUEST_COUNT = Counter("credit_scoring_requests_total", "Total prediction requests")
REQUEST_FAILURES = Counter("credit_scoring_request_failures_total", "Failed prediction requests")
REQUEST_LATENCY = Histogram("credit_scoring_request_latency_seconds", "Prediction latency")

app = FastAPI(title="Credit Scoring API", version="2.0")
model: OnnxScoringModel | None = None


@app.on_event("startup")
def load_model() -> None:
    global model
    logger.info("Loading ONNX model")
    model = OnnxScoringModel(MODEL_PATH, SCALER_PATH, FEATURES_PATH)


@app.get("/health")
def health() -> Dict[str, str]:
    return {"status": "ok"}


@app.post("/predict", response_model=PredictionResponse)
def predict(payload: CreditRequest) -> PredictionResponse:
    global model
    if model is None:
        raise HTTPException(status_code=503, detail="Model not loaded")

    REQUEST_COUNT.inc()
    start = time.perf_counter()
    try:
        result = model.predict(payload.model_dump())
    except Exception as exc:
        REQUEST_FAILURES.inc()
        logger.exception("Prediction failed")
        raise HTTPException(status_code=500, detail=str(exc)) from exc
    finally:
        REQUEST_LATENCY.observe(time.perf_counter() - start)

    return PredictionResponse(**result)


@app.get("/metrics")
def metrics() -> Response:
    return Response(generate_latest(), media_type=CONTENT_TYPE_LATEST)
