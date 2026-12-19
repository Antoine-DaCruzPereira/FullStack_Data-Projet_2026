from typing import Annotated

from fastapi import APIRouter, Path, Query, status

from app.api.deps import CurrentUser, ReviewServiceDep
from app.models.review import Review
from app.schemas.review import ReviewCreate, ReviewRead

router = APIRouter(tags=["reviews"])


@router.get("/items/{item_id}/reviews", response_model=list[ReviewRead])
def list_item_reviews(
    item_id: Annotated[int, Path(ge=1)],
    service: ReviewServiceDep,
    skip: Annotated[int, Query(ge=0)] = 0,
    limit: Annotated[int, Query(ge=1, le=100)] = 20,
) -> list[Review]:
    return service.list_for_item(item_id, skip=skip, limit=limit)


@router.post(
    "/reservations/{reservation_id}/reviews",
    response_model=ReviewRead,
    status_code=status.HTTP_201_CREATED,
)
def create_review(
    reservation_id: Annotated[int, Path(ge=1)],
    payload: ReviewCreate,
    service: ReviewServiceDep,
    current_user: CurrentUser,
) -> Review:
    return service.create(
        reservation_id,
        payload,
        current_user_id=current_user.id,
    )
