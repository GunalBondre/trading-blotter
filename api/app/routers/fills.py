from fastapi import APIRouter

router = APIRouter(prefix="/fills", tags=["fills"])

# TODO: POST /api/fills -> app.services.ingestion.ingest_fill
