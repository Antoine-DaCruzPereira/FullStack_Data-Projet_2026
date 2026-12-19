from datetime import datetime

from pydantic import BaseModel


class BadgeRead(BaseModel):
    code: str
    name: str
    description: str
    progress: int
    target: int
    earned: bool
    earned_at: datetime | None
