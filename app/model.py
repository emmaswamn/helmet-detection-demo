import io
from pathlib import Path

from PIL import Image
from ultralytics import YOLO

CLASS_NAMES = ("hat", "person")
WEIGHTS_PATH = Path(__file__).resolve().parent.parent / "weights" / "best.pt"

_model: YOLO | None = None


def get_model() -> YOLO:
    global _model
    if _model is None:
        if not WEIGHTS_PATH.is_file():
            raise FileNotFoundError(f"weights not found: {WEIGHTS_PATH}")
        _model = YOLO(str(WEIGHTS_PATH))
    return _model


def predict_image(image_bytes: bytes, conf: float = 0.25) -> tuple[list[dict], dict[str, int]]:
    image = Image.open(io.BytesIO(image_bytes)).convert("RGB")
    results = get_model().predict(source=image, conf=conf, device="cpu", verbose=False)
    result = results[0]

    detections: list[dict] = []
    summary = {"hat": 0, "person": 0}

    if result.boxes is not None:
        for box in result.boxes:
            class_id = int(box.cls.item())
            class_name = CLASS_NAMES[class_id]
            detections.append(
                {
                    "class": class_name,
                    "class_id": class_id,
                    "conf": round(float(box.conf.item()), 4),
                    "xyxy": [round(v, 1) for v in box.xyxy[0].tolist()],
                }
            )
            summary[class_name] += 1

    return detections, summary
