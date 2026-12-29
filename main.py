"""
STEP 6 - FastAPI BACKEND
Run:  uvicorn backend.main:app --reload --port 8000
Docs: http://127.0.0.1:8000/docs
"""
import json
from pathlib import Path
from typing import List

import joblib
import numpy as np
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

from backend.disease_info import DISEASE_INFO, EMERGENCY_SYMPTOMS

ROOT = Path(__file__).resolve().parent.parent
MODEL_PATH = ROOT / "models" / "disease_model.joblib"
METRICS_PATH = ROOT / "models" / "metrics.json"

if not MODEL_PATH.exists():
    raise RuntimeError("Model not found. Run `python train_model.py` first.")

bundle = joblib.load(MODEL_PATH)          # load the SAVED model (step 5)
model, encoder = bundle["model"], bundle["encoder"]
SYMPTOMS: List[str] = bundle["symptoms"]

app = FastAPI(title="Disease Prediction API", version="1.0",
              description="Predicts likely diseases from symptoms using a trained ML model.")
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])


class PredictRequest(BaseModel):
    symptoms: List[str] = Field(..., min_length=1, examples=[["fever", "cough", "fatigue"]])


class Prediction(BaseModel):
    disease: str
    probability: float
    emoji: str
    severity: str
    specialist: str
    description: str
    precautions: List[str]


class PredictResponse(BaseModel):
    top_prediction: Prediction
    alternatives: List[Prediction]
    all_probabilities: dict
    emergency_warning: bool
    model_name: str
    disclaimer: str


@app.get("/")
def root():
    return {"message": "Disease Prediction API is running", "docs": "/docs"}


@app.get("/health")
def health():
    return {"status": "ok", "model": bundle["model_name"], "n_symptoms": len(SYMPTOMS),
            "n_diseases": len(encoder.classes_)}


@app.get("/symptoms")
def symptoms():
    return {"symptoms": SYMPTOMS}


@app.get("/diseases")
def diseases():
    return {"diseases": list(encoder.classes_)}


@app.get("/metrics")
def metrics():
    if not METRICS_PATH.exists():
        raise HTTPException(404, "metrics.json not found. Run train_model.py")
    return json.loads(METRICS_PATH.read_text())


def _build(name: str, prob: float) -> Prediction:
    info = DISEASE_INFO.get(name, {})
    return Prediction(
        disease=name, probability=round(prob * 100, 2),
        emoji=info.get("emoji", "🩺"), severity=info.get("severity", "Unknown"),
        specialist=info.get("specialist", "General Physician"),
        description=info.get("description", ""), precautions=info.get("precautions", []))


@app.post("/predict", response_model=PredictResponse)
def predict(req: PredictRequest):
    unknown = [s for s in req.symptoms if s not in SYMPTOMS]
    if unknown:
        raise HTTPException(422, f"Unknown symptoms: {unknown}")

    x = np.zeros((1, len(SYMPTOMS)), dtype=int)       # one-hot symptom vector
    for s in req.symptoms:
        x[0, SYMPTOMS.index(s)] = 1

    proba = model.predict_proba(x)[0]
    order = np.argsort(proba)[::-1]
    ranked = [_build(encoder.classes_[i], float(proba[i])) for i in order]

    return PredictResponse(
        top_prediction=ranked[0],
        alternatives=ranked[1:3],
        all_probabilities={encoder.classes_[i]: round(float(proba[i]) * 100, 2) for i in order},
        emergency_warning=bool(EMERGENCY_SYMPTOMS & set(req.symptoms)),
        model_name=bundle["model_name"],
        disclaimer="Educational project only - not a medical diagnosis. Consult a doctor.")
