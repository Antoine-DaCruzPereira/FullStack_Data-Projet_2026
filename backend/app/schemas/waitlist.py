from datetime import date, datetime

from pydantic import BaseModel, ConfigDict, model_validator

from app.schemas.common import ItemBrief


class WaitlistCreate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    item_id: int
    date_debut: date
    date_fin: date

    @model_validator(mode="after")
    def validate_dates(self) -> "WaitlistCreate":
        if self.item_id < 1:
            raise ValueError("item_id doit être positif.")
        if self.date_fin <= self.date_debut:
            raise ValueError("date_fin doit être postérieure à date_debut.")
        return self


class WaitlistRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    item_id: int
    date_debut: date
    date_fin: date
    created_at: datetime
    item: ItemBrief
    available_now: bool = False
