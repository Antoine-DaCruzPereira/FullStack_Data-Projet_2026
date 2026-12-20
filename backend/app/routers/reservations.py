from typing import Annotated

from fastapi import APIRouter, Path, Query, status

from app.api.deps import CurrentUser, ReservationServiceDep
from app.models.reservation import Reservation
from app.models.user import User
from app.schemas.reservation import ReservationCreate, ReservationRead, ReservationUpdate

router = APIRouter(prefix="/reservations", tags=["reservations"])


@router.post("", response_model=ReservationRead, status_code=status.HTTP_201_CREATED)
def create_reservation(
    payload: ReservationCreate,
    service: ReservationServiceDep,
    current_user: CurrentUser,
) -> Reservation:
    return service.create(
        item_id=payload.item_id,
        borrower_id=current_user.id,
        date_debut=payload.date_debut,
        date_fin=payload.date_fin,
    )


@router.get("", response_model=list[ReservationRead])
def list_reservations(
    service: ReservationServiceDep,
    current_user: CurrentUser,
    item_id: Annotated[int | None, Query(ge=1)] = None,
    skip: Annotated[int, Query(ge=0)] = 0,
    limit: Annotated[int, Query(ge=1, le=100)] = 20,
) -> list[Reservation]:
    return service.list_for_user(
        user_id=current_user.id,
        item_id=item_id,
        skip=skip,
        limit=limit,
    )


@router.get("/me", response_model=list[ReservationRead])
def list_my_reservations(
    service: ReservationServiceDep,
    current_user: CurrentUser,
    skip: Annotated[int, Query(ge=0)] = 0,
    limit: Annotated[int, Query(ge=1, le=100)] = 20,
) -> list[Reservation]:
    return service.list_for_borrower(
        borrower_id=current_user.id,
        skip=skip,
        limit=limit,
    )


@router.get("/{reservation_id}", response_model=ReservationRead)
def get_reservation(
    reservation_id: Annotated[int, Path(ge=1)],
    service: ReservationServiceDep,
    current_user: CurrentUser,
) -> Reservation:
    return service.get(reservation_id, user_id=current_user.id)


@router.patch("/{reservation_id}", response_model=ReservationRead)
def update_reservation(
    reservation_id: Annotated[int, Path(ge=1)],
    payload: ReservationUpdate,
    service: ReservationServiceDep,
    current_user: CurrentUser,
) -> Reservation:
    return service.update_status(
        reservation_id,
        status=payload.statut,
        current_user_id=current_user.id,
    )
