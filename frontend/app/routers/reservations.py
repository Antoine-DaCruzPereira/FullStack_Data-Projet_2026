from typing import Annotated
from urllib.parse import urlencode

from fastapi import APIRouter, Form, Request
from fastapi.responses import RedirectResponse, Response

from app.api_client import ApiError, api_client
from app.auth import Token
from app.templating import templates

router = APIRouter(tags=["reservations"])


@router.get("/mes-reservations")
def my_reservations(request: Request, token: Token) -> Response:
    reservations = api_client.list_my_reservations(token=token)
    return templates.TemplateResponse(
        request,
        "reservations/list.html",
        {"reservations": reservations},
    )


@router.post("/reservations/{reservation_id}")
def update_reservation(
    reservation_id: int,
    token: Token,
    item_id: Annotated[int, Form()],
    statut: Annotated[str, Form()],
) -> Response:
    try:
        api_client.update_reservation(
            reservation_id,
            token=token,
            statut=statut,
        )
    except ApiError as exc:
        if exc.status_code != 409:
            raise
        message = "Cette réservation a déjà changé de statut."
        query = urlencode({"message": message})
        return RedirectResponse(f"/items/{item_id}?{query}", status_code=303)
    return RedirectResponse(f"/items/{item_id}", status_code=303)
