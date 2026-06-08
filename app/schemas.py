from pydantic import BaseModel, Field


class Detection(BaseModel):
    class_name: str = Field(alias="class")
    class_id: int
    conf: float
    xyxy: list[float]

    model_config = {"populate_by_name": True}


class DetectSummary(BaseModel):
    hat: int = 0
    person: int = 0


class DetectResponse(BaseModel):
    detections: list[Detection]
    summary: DetectSummary


class HealthResponse(BaseModel):
    status: str
    model: str
    classes: list[str]
