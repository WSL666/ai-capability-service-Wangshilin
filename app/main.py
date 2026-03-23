from __future__ import annotations

import logging
import time
import uuid

from dotenv import load_dotenv
from fastapi import FastAPI
from fastapi.responses import JSONResponse

from app.capabilities import CAPABILITY_REGISTRY, CapabilityError
from app.schemas import CapabilityRunRequest

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s [%(name)s] %(message)s",
)
logger = logging.getLogger("capability-service")
load_dotenv()

app = FastAPI(
    title="Capability Service",
    version="1.0.0",
    description="Minimal production-ready service for unified model capability execution.",
)


@app.get("/healthz")
def healthz() -> dict:
    return {"ok": True}


@app.post("/v1/capabilities/run")
def run_capability(payload: CapabilityRunRequest) -> JSONResponse:
    start = time.perf_counter()
    request_id = payload.request_id or str(uuid.uuid4())
    capability_name = payload.capability

    try:
        handler = CAPABILITY_REGISTRY.get(capability_name)
        if handler is None:
            raise CapabilityError(
                code="CAPABILITY_NOT_FOUND",
                message=f"Unsupported capability: {capability_name}",
                details={"supported": sorted(CAPABILITY_REGISTRY.keys())},
            )

        data = handler(payload.input)
        elapsed_ms = int((time.perf_counter() - start) * 1000)
        logger.info(
            "capability run success request_id=%s capability=%s elapsed_ms=%d",
            request_id,
            capability_name,
            elapsed_ms,
        )
        return JSONResponse(
            status_code=200,
            content={
                "ok": True,
                "data": data,
                "meta": {
                    "request_id": request_id,
                    "capability": capability_name,
                    "elapsed_ms": elapsed_ms,
                },
            },
        )
    except CapabilityError as exc:
        elapsed_ms = int((time.perf_counter() - start) * 1000)
        logger.warning(
            "capability run failed request_id=%s capability=%s code=%s elapsed_ms=%d",
            request_id,
            capability_name,
            exc.code,
            elapsed_ms,
        )
        return JSONResponse(
            status_code=400 if exc.code == "INVALID_INPUT" else 404,
            content={
                "ok": False,
                "error": {
                    "code": exc.code,
                    "message": exc.message,
                    "details": exc.details,
                },
                "meta": {
                    "request_id": request_id,
                    "capability": capability_name,
                    "elapsed_ms": elapsed_ms,
                },
            },
        )
    except Exception:
        elapsed_ms = int((time.perf_counter() - start) * 1000)
        logger.exception(
            "unexpected error request_id=%s capability=%s elapsed_ms=%d",
            request_id,
            capability_name,
            elapsed_ms,
        )
        return JSONResponse(
            status_code=500,
            content={
                "ok": False,
                "error": {
                    "code": "INTERNAL_ERROR",
                    "message": "Internal server error",
                    "details": {},
                },
                "meta": {
                    "request_id": request_id,
                    "capability": capability_name,
                    "elapsed_ms": elapsed_ms,
                },
            },
        )
