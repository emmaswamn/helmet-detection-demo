from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI, File, HTTPException, Query, UploadFile
from fastapi.staticfiles import StaticFiles

from app.model import CLASS_NAMES, WEIGHTS_PATH, get_model, predict_image
from app.schemas import DetectResponse, DetectSummary, HealthResponse

MAX_UPLOAD_BYTES = 10 * 1024 * 1024


@asynccontextmanager
async def lifespan(app: FastAPI):
    get_model()
    yield


app = FastAPI(
    title="Helmet Detection Demo",
    description="SHWD fine-tuned YOLO26n · hat / person detection",
    version="0.1.0",
    lifespan=lifespan,
)


@app.get("/health", response_model=HealthResponse)
async def health() -> HealthResponse:
    return HealthResponse(
        status="ok",
        model=WEIGHTS_PATH.name,
        classes=list(CLASS_NAMES),
    )


@app.post("/api/v1/detect", response_model=DetectResponse)
async def detect(
    file: UploadFile = File(...),
    conf: float = Query(0.25, ge=0.0, le=1.0),
) -> DetectResponse:
    if file.content_type and not file.content_type.startswith("image/"):
        raise HTTPException(status_code=400, detail="file must be an image")

    image_bytes = await file.read()
    if not image_bytes:
        raise HTTPException(status_code=400, detail="empty file")
    if len(image_bytes) > MAX_UPLOAD_BYTES:
        raise HTTPException(status_code=400, detail="file too large (max 10MB)")

    try:
        detections, summary = predict_image(image_bytes, conf=conf)
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc)) from exc

    return DetectResponse(
        detections=detections,
        summary=DetectSummary(**summary),
    )


STATIC_DIR = Path(__file__).resolve().parent.parent / "static"
app.mount("/", StaticFiles(directory=str(STATIC_DIR), html=True), name="static")
