from pydantic import BaseModel, ConfigDict


class UserPublic(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    display_name: str


class TagRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    label: str


class ItemBrief(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    titre: str
    owner_id: int
    owner: UserPublic
