from typing import Annotated

from fastapi import APIRouter, Path, Response, status

from app.api.deps import CurrentUser, WaitlistServiceDep
from app.schemas.waitlist import WaitlistCreate, WaitlistRead

router = APIRouter(prefix="/waitlist", tags=["waitlist"])


@router.post("", response_model=WaitlistRead, status_code=status.HTTP_201_CREATED)
def create_waitlist_entry(
    payload: WaitlistCreate,
    service: WaitlistServiceDep,
    current_user: CurrentUser,
) -> WaitlistRead:
    return service.create(payload, user_id=current_user.id)


@router.get("/me", response_model=list[WaitlistRead])
def list_my_waitlist(
    service: WaitlistServiceDep,
    current_user: CurrentUser,
) -> list[WaitlistRead]:
    return service.list_for_user(current_user.id)


@router.delete("/{entry_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_waitlist_entry(
    entry_id: Annotated[int, Path(ge=1)],
    service: WaitlistServiceDep,
    current_user: CurrentUser,
) -> Response:
    service.delete(entry_id, user_id=current_user.id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
