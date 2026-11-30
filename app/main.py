"""Stateless thermal alert rules for SmartHome."""

import os
import socket
from typing import Annotated

from fastapi import FastAPI
from pydantic import BaseModel, Field, StringConstraints


RELEASE = "rules-v2"
REVISION = os.getenv("APP_REVISION", "local")
TEMPERATURE_THRESHOLD = 30.0
app = FastAPI(title="SmartHome Rules")


class Reading(BaseModel):
    device_id: Annotated[str, StringConstraints(min_length=1, max_length=64, strip_whitespace=True)]
    temperature_c: Annotated[float, Field(ge=-100, le=150, allow_inf_nan=False)]


@app.get("/")
def version():
    return {"app": "rules", "release": RELEASE, "revision": REVISION, "pod": socket.gethostname()}


@app.get("/health/live")
def live():
    return {"status": "alive"}


@app.get("/health/ready")
def ready():
    return {"status": "ready"}


@app.post("/rules/evaluate")
def evaluate(reading: Reading):
    return {
        "device_id": reading.device_id,
        "temperature_c": reading.temperature_c,
        "threshold_c": TEMPERATURE_THRESHOLD,
        "alert": reading.temperature_c >= TEMPERATURE_THRESHOLD,
    }
