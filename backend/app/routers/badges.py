from fastapi import APIRouter

from app.api.deps import BadgeServiceDep, CurrentUser
from app.schemas.badge import BadgeRead

router = APIRouter(prefix="/badges", tags=["badges"])


@router.get("/me", response_model=list[BadgeRead])
def list_my_badges(
    service: BadgeServiceDep,
    current_user: CurrentUser,
) -> list[BadgeRead]:
    return service.list_for_user(current_user.id)
