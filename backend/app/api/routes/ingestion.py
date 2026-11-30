
from fastapi import APIRouter, HTTPException, Query

from app.services.ingestion.urlhaus_ingestion import ingest_urlhaus_records
from app.services.ingestion.malwarebazaar_ingestion import (
    ingest_malwarebazaar_records,
)
from app.services.ingestion.feodo_tracker_ingestion import (
    ingest_feodo_tracker_records,
)
from app.services.ingestion.sslbl_ingestion import (
    ingest_sslbl_records,
)

router = APIRouter(prefix="/ingestion", tags=["Data Ingestion"])


@router.post("/urlhaus")
def ingest_urlhaus(limit: int = Query(default=5, ge=1, le=100)):
    try:
        stats = ingest_urlhaus_records(limit=limit)
        return {"source": "URLhaus", "status": "completed", "stats": stats}
    except Exception as exc:
        raise HTTPException(
            status_code=500,
            detail=f"URLhaus ingestion failed: {exc}",
        ) from exc


@router.post("/malwarebazaar")
def ingest_malwarebazaar(limit: int = Query(default=5, ge=1, le=100)):
    try:
        stats = ingest_malwarebazaar_records(limit=limit)
        return {
            "source": "MalwareBazaar",
            "status": "completed",
            "stats": stats,
        }
    except Exception as exc:
        raise HTTPException(
            status_code=500,
            detail=f"MalwareBazaar ingestion failed: {exc}",
        ) from exc


@router.post("/feodo-tracker")
def ingest_feodo_tracker(limit: int = Query(default=5, ge=1, le=100)):
    try:
        stats = ingest_feodo_tracker_records(limit=limit)
        return {
            "source": "Feodo Tracker",
            "status": "completed",
            "stats": stats,
        }
    except Exception as exc:
        raise HTTPException(
            status_code=500,
            detail=f"Feodo Tracker ingestion failed: {exc}",
        ) from exc


@router.post("/sslbl")
def ingest_sslbl(limit: int = Query(default=5, ge=1, le=100)):
    try:
        stats = ingest_sslbl_records(limit=limit)
        return {"source": "SSLBL", "status": "completed", "stats": stats}
    except Exception as exc:
        raise HTTPException(
            status_code=500,
            detail=f"SSLBL ingestion failed: {exc}",
        ) from exc
