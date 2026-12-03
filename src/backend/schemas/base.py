from datetime import datetime, timezone
from typing import Annotated

from pydantic import AfterValidator, BaseModel, ConfigDict
from pydantic.alias_generators import to_camel

from models.map import to_naive_utc


class ApiModel(BaseModel):
    model_config = ConfigDict(alias_generator=to_camel, populate_by_name=True, from_attributes=True)


def mark_utc(value: datetime) -> datetime:
    """Send times as UTC, e.g. 2026-12-03T12:00:00Z."""
    return value if value.tzinfo else value.replace(tzinfo=timezone.utc)


UtcIn = Annotated[datetime, AfterValidator(to_naive_utc)]  # request times
UtcOut = Annotated[datetime, AfterValidator(mark_utc)]  # response times