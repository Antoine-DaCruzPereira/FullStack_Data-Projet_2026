from urllib.parse import urlencode

from fastapi import APIRouter, Request
from fastapi.responses import RedirectResponse, Response

from app.api_client import api_client
from app.auth import Token
from app.templating import templates

router = APIRouter(tags=["profile"])


@router.get("/profil")
def member_profile(request: Request, token: Token, message: str | None = None) -> Response:
    if token is None:
        query = urlencode({"suivant": request.url.path})
        return RedirectResponse(f"/connexion?{query}", status_code=303)

    member = api_client.me(token=token)
    items = api_client.list_my_items(token=token)
    waitlist = api_client.list_waitlist(token=token)
    badges = api_client.list_badges(token=token)
    return templates.TemplateResponse(
        request,
        "profile.html",
        {
            "member": member,
            "items": items,
            "waitlist": waitlist,
            "badges": badges,
            "has_earned_badge": any(badge["earned"] for badge in badges),
            "message": message,
        },
    )


@router.post("/profil/waitlist/{entry_id}")
def cancel_waitlist_entry(entry_id: int, token: Token) -> Response:
    if token is None:
        query = urlencode({"suivant": "/profil"})
        return RedirectResponse(f"/connexion?{query}", status_code=303)
    api_client.delete_waitlist_entry(entry_id, token=token)
    message = urlencode({"message": "Suivi du créneau annulé"})
    return RedirectResponse(f"/profil?{message}", status_code=303)
