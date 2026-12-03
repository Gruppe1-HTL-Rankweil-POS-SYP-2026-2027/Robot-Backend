from typing import Annotated

from pydantic import Field

from models.map import MapSource
from schemas.base import ApiModel, UtcIn, UtcOut

Cell = Annotated[int, Field(ge=-1, le=100)]


class CreateMapRequest(ApiModel):
    name: str | None = Field(default=None, min_length=1, max_length=100) 
    source: MapSource
    frame: str = Field(..., min_length=1)
    recorded_at: UtcIn
    resolution: float = Field(..., gt=0)
    width: int = Field(..., gt=0)
    height: int = Field(..., gt=0)
    origin_x: float
    origin_y: float
    origin_yaw: float = 0.0
    data: list[Cell]


class MapSummary(ApiModel):
    id: int
    name: str
    source: MapSource
    frame: str
    created_at: UtcOut
    recorded_at: UtcOut
    resolution: float
    width: int
    height: int
    origin_x: float
    origin_y: float
    origin_yaw: float


class Map(MapSummary):
    data: list[int]