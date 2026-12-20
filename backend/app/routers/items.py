from decimal import Decimal
from typing import Annotated

from fastapi import APIRouter, Path, Query, Response, status

from app.api.deps import CurrentUser, ItemServiceDep
from app.models.user import User
from app.schemas.item import ItemCreate, ItemFilterOptions, ItemRead, ItemUpdate

router = APIRouter(prefix="/items", tags=["items"])


@router.get("", response_model=list[ItemRead])
def list_items(
    service: ItemServiceDep,
    skip: Annotated[int, Query(ge=0)] = 0,
    limit: Annotated[int, Query(ge=1, le=100)] = 20,
    q: Annotated[str | None, Query(max_length=120)] = None,
    disponible: bool | None = None,
    tag: Annotated[str | None, Query(max_length=40)] = None,
    prix_min: Annotated[Decimal | None, Query(ge=0)] = None,
    prix_max: Annotated[Decimal | None, Query(ge=0)] = None,
) -> list[ItemRead]:
    return service.list(
        skip=skip,
        limit=limit,
        query=q,
        available=disponible,
        tag=tag,
        minimum_price=prix_min,
        maximum_price=prix_max,
    )


@router.get("/filters", response_model=ItemFilterOptions)
def item_filter_options(service: ItemServiceDep) -> ItemFilterOptions:
    return service.filter_options()


@router.post("", response_model=ItemRead, status_code=status.HTTP_201_CREATED)
def create_item(
    payload: ItemCreate,
    service: ItemServiceDep,
    current_user: CurrentUser,
) -> ItemRead:
    return service.create(payload, owner_id=current_user.id)


@router.get("/me", response_model=list[ItemRead])
def list_my_items(
    service: ItemServiceDep,
    current_user: CurrentUser,
    skip: Annotated[int, Query(ge=0)] = 0,
    limit: Annotated[int, Query(ge=1, le=100)] = 100,
) -> list[ItemRead]:
    return service.list_for_owner(
        owner_id=current_user.id,
        skip=skip,
        limit=limit,
    )


@router.get("/{item_id}", response_model=ItemRead)
def get_item(
    item_id: Annotated[int, Path(ge=1)],
    service: ItemServiceDep,
) -> ItemRead:
    return service.get(item_id)


@router.put("/{item_id}", response_model=ItemRead)
def replace_item(
    item_id: Annotated[int, Path(ge=1)],
    payload: ItemCreate,
    service: ItemServiceDep,
    current_user: CurrentUser,
) -> ItemRead:
    update = ItemUpdate.model_validate(payload.model_dump())
    return service.update(item_id, update, current_user_id=current_user.id)


@router.patch("/{item_id}", response_model=ItemRead)
def update_item(
    item_id: Annotated[int, Path(ge=1)],
    payload: ItemUpdate,
    service: ItemServiceDep,
    current_user: CurrentUser,
) -> ItemRead:
    return service.update(item_id, payload, current_user_id=current_user.id)


@router.delete(
    "/{item_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    response_class=Response,
)
def delete_item(
    item_id: Annotated[int, Path(ge=1)],
    service: ItemServiceDep,
    current_user: CurrentUser,
) -> Response:
    service.delete(item_id, current_user_id=current_user.id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
