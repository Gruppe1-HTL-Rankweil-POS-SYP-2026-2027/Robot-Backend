import enum
from datetime import datetime, timezone

from sqlalchemy import JSON, Column, DateTime, Enum, Float, Integer, String

from database import Base


def to_naive_utc(value: datetime) -> datetime:
    if value.tzinfo is not None:
        value = value.astimezone(timezone.utc).replace(tzinfo=None)
    return value


def now() -> datetime:
    return to_naive_utc(datetime.now(timezone.utc)).replace(microsecond=0)


class MapSource(str, enum.Enum):
    ODOMETRY_BASELINE = "odometry_baseline"
    SLAM_TOOLBOX = "slam_toolbox"


class DBMap(Base):
    __tablename__ = "maps"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    created_at = Column(DateTime, nullable=False)
    recorded_at = Column(DateTime, nullable=False)
    source = Column(Enum(MapSource), nullable=False)
    frame = Column(String, nullable=False)
    resolution = Column(Float, nullable=False) 
    width = Column(Integer, nullable=False) 
    height = Column(Integer, nullable=False)
    origin_x = Column(Float, nullable=False)
    origin_y = Column(Float, nullable=False)
    origin_yaw = Column(Float, nullable=False)
    data = Column(JSON, nullable=False) 