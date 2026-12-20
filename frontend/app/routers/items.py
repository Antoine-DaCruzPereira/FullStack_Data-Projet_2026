from datetime import date
from decimal import Decimal
from typing import Annotated
from urllib.parse import urlencode

from fastapi import APIRouter, Form, Query, Request
from fastapi.responses import RedirectResponse, Response

from app.api_client import ApiError, api_client
from app.auth import Token
from app.templating import templates

router = APIRouter(prefix="/items", tags=["items"])


def item_form(
    request: Request,
    *,
    values: dict[str, object] | None = None,
    errors: list[str] | None = None,
    status_code: int = 200,
) -> Response:
    return templates.TemplateResponse(
        request,
        "items/form.html",
        {"values": values or {}, "errors": errors or []},
        status_code=status_code,
    )


def item_detail(
    request: Request,
    item_id: int,
    *,
    token: str | None,
    errors: list[str] | None = None,
    date_values: dict[str, str] | None = None,
    message: str | None = None,
    waitlist_action: bool = False,
    status_code: int = 200,
) -> Response:
    item = api_client.get_item(item_id)
    reviews = api_client.list_reviews(item_id)
    reservations = api_client.list_reservations(token=token, item_id=item_id) if token else []
    current_user = api_client.me(token=token) if token else None
    return templates.TemplateResponse(
        request,
        "items/detail.html",
        {
            "item": item,
            "reviews": reviews,
            "reservations": reservations,
            "current_user": current_user,
            "errors": errors or [],
            "date_values": date_values or {},
            "message": message,
            "waitlist_action": waitlist_action,
        },
        status_code=status_code,
    )


@router.get("")
def list_items(
    request: Request,
    token: Token,
    q: str | None = None,
    disponible: bool | None = None,
    tag: str | None = None,
    prix_min: Annotated[Decimal | None, Query(ge=0)] = None,
    prix_max: Annotated[Decimal | None, Query(ge=0)] = None,
    skip: Annotated[int, Query(ge=0)] = 0,
) -> Response:
    filter_options = api_client.item_filter_options()
    items = api_client.list_items(
        q=q,
        disponible=disponible,
        tag=tag,
        prix_min=prix_min,
        prix_max=prix_max,
        skip=skip,
        token=token,
    )
    return templates.TemplateResponse(
        request,
        "items/list.html",
        {
            "items": items,
            "q": q or "",
            "disponible": disponible,
            "tag": tag or "",
            "tags": filter_options["tags"],
            "maximum_available_price": filter_options["maximum_available_price"],
            "prix_min": prix_min,
            "prix_max": prix_max,
        },
    )


@router.get("/new")
def new_item_page(request: Request) -> Response:
    return item_form(request)


@router.post("")
def create_item(
    request: Request,
    token: Token,
    titre: Annotated[str, Form()],
    tarif_jour: Annotated[str, Form()],
    description: Annotated[str, Form()] = "",
    disponible: Annotated[bool, Form()] = False,
    tags: Annotated[str, Form()] = "",
) -> Response:
    values = {
        "titre": titre,
        "tarif_jour": tarif_jour,
        "description": description,
        "disponible": disponible,
        "tags": tags,
    }
    try:
        item = api_client.create_item(
            token=token,
            titre=titre,
            tarif_jour=tarif_jour,
            description=description or None,
            disponible=disponible,
            tags=[tag.strip() for tag in tags.split(",") if tag.strip()],
        )
    except ApiError as exc:
        if exc.status_code != 422:
            raise
        return item_form(request, values=values, errors=exc.messages(), status_code=422)
    return RedirectResponse(f"/items/{item['id']}", status_code=303)


@router.get("/{item_id}")
def get_item(
    request: Request,
    item_id: int,
    token: Token,
    message: str | None = None,
) -> Response:
    return item_detail(request, item_id, token=token, message=message)


@router.post("/{item_id}/reservations")
def create_reservation(
    request: Request,
    item_id: int,
    token: Token,
    date_debut: Annotated[date, Form()],
    date_fin: Annotated[date, Form()],
) -> Response:
    try:
        api_client.create_reservation(
            token=token,
            item_id=item_id,
            date_debut=date_debut,
            date_fin=date_fin,
        )
    except ApiError as exc:
        if exc.status_code not in (409, 422):
            raise
        return item_detail(
            request,
            item_id,
            token=token,
            errors=exc.messages(),
            date_values={
                "date_debut": date_debut.isoformat(),
                "date_fin": date_fin.isoformat(),
            },
            waitlist_action=exc.status_code == 409,
            status_code=exc.status_code,
        )
    message = urlencode({"message": "Réservation envoyée"})
    return RedirectResponse(f"/items/{item_id}?{message}", status_code=303)


@router.post("/{item_id}/waitlist")
def create_waitlist_entry(
    request: Request,
    item_id: int,
    token: Token,
    date_debut: Annotated[date, Form()],
    date_fin: Annotated[date, Form()],
) -> Response:
    if token is None:
        query = urlencode({"suivant": f"/items/{item_id}"})
        return RedirectResponse(f"/connexion?{query}", status_code=303)
    try:
        api_client.create_waitlist_entry(
            token=token,
            item_id=item_id,
            date_debut=date_debut,
            date_fin=date_fin,
        )
    except ApiError as exc:
        if exc.status_code not in (403, 404, 409, 422):
            raise
        return item_detail(
            request,
            item_id,
            token=token,
            errors=exc.messages(),
            date_values={
                "date_debut": date_debut.isoformat(),
                "date_fin": date_fin.isoformat(),
            },
            status_code=exc.status_code,
        )
    message = urlencode({"message": "Créneau ajouté à votre liste d'attente"})
    return RedirectResponse(f"/profil?{message}", status_code=303)


@router.post("/{item_id}/reviews")
def create_review(
    request: Request,
    item_id: int,
    token: Token,
    reservation_id: Annotated[int, Form()],
    note: Annotated[int, Form()],
    commentaire: Annotated[str, Form()] = "",
) -> Response:
    try:
        api_client.create_review(
            reservation_id,
            token=token,
            note=note,
            commentaire=commentaire or None,
        )
    except ApiError as exc:
        if exc.status_code not in (409, 422):
            raise
        return item_detail(
            request,
            item_id,
            token=token,
            errors=exc.messages(),
            status_code=exc.status_code,
        )
    message = urlencode({"message": "Avis enregistré"})
    return RedirectResponse(f"/items/{item_id}?{message}", status_code=303)
