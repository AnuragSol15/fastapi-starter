from fastapi import APIRouter, UploadFile, File, Form, HTTPException
from fastapi.responses import StreamingResponse
from app.services.normalizer import (
    read_csv_bytes,
    normalize_pipeline,
    dataframe_to_csv_bytes,
)
from app.core.config import settings
import json

router = APIRouter(prefix="/v1/etl", tags=["ETL"])


@router.post("/normalize/csv", summary="Upload CSV, normalize, and return cleaned CSV")
async def normalize_csv(
    file: UploadFile = File(...),
    date_cols: str = Form(""),
    num_cols: str = Form(""),
    dedupe_on: str = Form(""),
    lowercase_cols: str = Form(""),
    fill_na: str = Form(""),
):
    content = await file.read()

    # Validate file size
    max_bytes = settings.MAX_UPLOAD_SIZE_MB * 1024 * 1024
    if len(content) > max_bytes:
        raise HTTPException(status_code=413, detail="File too large")

    df = read_csv_bytes(content)

    # Parse optional params
    date_cols_list = [c.strip().lower() for c in date_cols.split(",") if c.strip()]
    num_cols_list = [c.strip().lower() for c in num_cols.split(",") if c.strip()]
    dedupe_list = [c.strip().lower() for c in dedupe_on.split(",") if c.strip()]
    lowercase_list = [c.strip().lower() for c in lowercase_cols.split(",") if c.strip()]
    fill_na_dict = json.loads(fill_na) if fill_na else None

    cleaned = normalize_pipeline(
        df,
        date_cols=date_cols_list or None,
        num_cols=num_cols_list or None,
        missing_strategies=fill_na_dict,
        dedupe_on=dedupe_list or None,
        lowercase_cols=lowercase_list or None,
    )

    out_bytes = dataframe_to_csv_bytes(cleaned)
    return StreamingResponse(
        iter([out_bytes]),
        media_type="text/csv",
        headers={"Content-Disposition": f"attachment; filename=cleaned_{file.filename}"},
    )
