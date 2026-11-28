from pathlib import Path

import joblib
import pandas as pd
from fastapi import FastAPI
from pydantic import BaseModel

app = FastAPI(title="API de credit scoring")

# El pipeline se carga una vez al iniciar la aplicación.
ruta_modelo = Path(__file__).with_name("pipeline_credit_scoring.joblib")
pipeline = joblib.load(ruta_modelo)
columnas = list(pipeline.feature_names_in_)
indice_incumplimiento = pipeline.classes_.tolist().index(1)


class SolicitudCredito(BaseModel):
    person_age: int
    person_income: float
    person_emp_length: float | None
    loan_amnt: float
    person_home_ownership: str
    loan_intent: str


@app.get("/")
def inicio():
    return {"mensaje": "API de credit scoring activa"}


@app.post("/predict")
def predecir(solicitud: SolicitudCredito):
    fila = pd.DataFrame([solicitud.model_dump()], columns=columnas)
    fila["person_emp_length"] = fila["person_emp_length"].astype(float)

    clase = int(pipeline.predict(fila)[0])
    probabilidad = float(pipeline.predict_proba(fila)[0, indice_incumplimiento])
    return {
        "clase_predicha": clase,
        "probabilidad_incumplimiento": probabilidad,
    }
