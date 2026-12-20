from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator

from app.schemas.common import TagRead, UserPublic


def normalize_tags(values: list[str]) -> list[str]:
    normalized = [value.strip().lower() for value in values]
    if len(set(normalized)) != len(normalized):
        raise ValueError("Les tags doivent être uniques.")
    if any(not value or len(value) > 40 for value in normalized):
        raise ValueError("Chaque tag doit contenir entre 1 et 40 caractères.")
    return normalized


class ItemCreate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    titre: str = Field(min_length=3, max_length=120)
    description: str | None = Field(default=None, max_length=5000)
    tarif_jour: Decimal = Field(gt=0, max_digits=8, decimal_places=2)
    disponible: bool = True
    tags: list[str] = Field(default_factory=list, max_length=10)

    @field_validator("tags")
    @classmethod
    def validate_tags(cls, values: list[str]) -> list[str]:
        return normalize_tags(values)


class ItemUpdate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    titre: str | None = Field(default=None, min_length=3, max_length=120)
    description: str | None = Field(default=None, max_length=5000)
    tarif_jour: Decimal | None = Field(default=None, gt=0, max_digits=8, decimal_places=2)
    disponible: bool | None = None
    tags: list[str] | None = Field(default=None, max_length=10)

    @field_validator("tags")
    @classmethod
    def validate_tags(cls, values: list[str] | None) -> list[str] | None:
        return None if values is None else normalize_tags(values)

    @model_validator(mode="after")
    def reject_null_for_required_fields(self) -> "ItemUpdate":
        for field in ("titre", "tarif_jour", "disponible", "tags"):
            if field in self.model_fields_set and getattr(self, field) is None:
                raise ValueError(f"{field} ne peut pas être null.")
        return self


class ItemRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    owner_id: int
    titre: str
    description: str | None
    tarif_jour: Decimal
    disponible: bool
    created_at: datetime
    owner: UserPublic
    tags: list[TagRead]
    average_rating: float | None = None
    review_count: int = 0


class ItemFilterOptions(BaseModel):
    tags: list[str]
    maximum_available_price: Decimal | None
