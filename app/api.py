from pathlib import Path

import joblib
import pandas as pd

from fastapi import FastAPI
from pydantic import BaseModel, Field
from typing import Literal

import time
from prometheus_client import Counter, Histogram, generate_latest, CONTENT_TYPE_LATEST
from fastapi import Response

# Rutas de los modelos
BASE_DIR = Path(__file__).resolve().parents[1]
MODEL_DIR = BASE_DIR / "models"

# Cargar modelos
preprocessor = joblib.load(MODEL_DIR / "preprocessor.joblib")
model = joblib.load(MODEL_DIR / "xgboost_fraude.joblib")


# Inicializar API
app = FastAPI(
    title="Fraud Detection API",
    description="API para la predicción de transacciones fraudulentas",
    version="1.0.0"
)

# Métricas Prometheus
REQUEST_COUNT = Counter(
    "api_requests_total",
    "Total de solicitudes recibidas por la API",
    ["method", "endpoint", "status"]
)

REQUEST_LATENCY = Histogram(
    "api_request_latency_seconds",
    "Tiempo de respuesta de la API",
    ["endpoint"]
)

# Middleware para registrar métricas
@app.middleware("http")
async def monitor_requests(request, call_next):
    start_time = time.time()

    response = await call_next(request)

    duration = time.time() - start_time
    endpoint = request.url.path

    REQUEST_COUNT.labels(
        method=request.method,
        endpoint=endpoint,
        status=response.status_code
    ).inc()

    REQUEST_LATENCY.labels(endpoint=endpoint).observe(duration)
    
    return response

# Esquema de entrada
class Transaction(BaseModel):
    step: int = Field(ge=0)
    type: Literal["CASH_IN", "CASH_OUT", "DEBIT", "PAYMENT", "TRANSFER"]
    amount: float = Field(ge=0)
    oldbalanceOrg: float = Field(ge=0)
    newbalanceOrig: float = Field(ge=0)
    oldbalanceDest: float = Field(ge=0)
    newbalanceDest: float = Field(ge=0)


@app.get("/")
def home():
    return {
        "message": "Fraud Detection API is running",
        "version": "1.0.0"
    }


@app.get("/health")
def health():
    return {"status": "healthy"}


@app.post("/predict")
def predict(transaction: Transaction):

    # Convertir entrada en DataFrame
    data = pd.DataFrame([transaction.model_dump()])

    # Aplicar preprocesamiento
    X = preprocessor.transform(data)

    # Generar predicción
    prediction = int(model.predict(X)[0])
    probability = float(model.predict_proba(X)[0][1])

    return {
        "prediction": prediction,
        "classification": (
            "Fraudulent" if prediction == 1 else "Legitimate"
        ),
        "fraud_probability": round(probability, 6)
    }

@app.get("/metrics")
def metrics():
    return Response(
        content=generate_latest(),
        media_type=CONTENT_TYPE_LATEST
    )
