from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
from typing import Optional, Any
from uuid import uuid4
from datetime import datetime, timezone
import os, httpx

def now():
    return datetime.now(timezone.utc).isoformat()

def make_app(name: str, description: str):
    app = FastAPI(title=name, description=description, version="1.0.0")
    app.state.records = {}
    app.state.sequence = 0
    @app.get("/health")
    def health():
        return {"status":"healthy","service":name,"timestamp":now()}
    @app.get("/")
    def root():
        return {"service":name,"description":description,"docs":"/docs"}
    return app

def call_service(env_name: str, path: str, method="GET", payload=None):
    base = os.getenv(env_name)
    if not base:
        raise HTTPException(status_code=503, detail=f"{env_name} is not configured")
    try:
        with httpx.Client(timeout=5.0) as client:
            response = client.request(method, base.rstrip("/") + path, json=payload)
            response.raise_for_status()
            return response.json()
    except httpx.HTTPError as exc:
        raise HTTPException(status_code=502, detail=f"Downstream service error: {exc}")
