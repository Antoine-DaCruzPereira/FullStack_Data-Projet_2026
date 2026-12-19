from typing import Annotated

from fastapi import APIRouter, Form, Request
from fastapi.responses import RedirectResponse, Response

from app.api_client import ApiError, api_client
from app.auth import COOKIE_NAME, COOKIE_SECURE, local_return_path
from app.templating import templates

router = APIRouter()


@router.get("/connexion")
def login_page(request: Request, suivant: str | None = None) -> Response:
    return templates.TemplateResponse(
        request,
        "auth/login.html",
        {"suivant": local_return_path(suivant)},
    )


@router.post("/connexion")
def login(
    request: Request,
    email: Annotated[str, Form()],
    password: Annotated[str, Form()],
    suivant: Annotated[str | None, Form()] = None,
) -> Response:
    try:
        token = api_client.login(email=email, password=password)
    except ApiError as exc:
        if exc.status_code != 401:
            raise
        return templates.TemplateResponse(
            request,
            "auth/login.html",
            {
                "suivant": local_return_path(suivant),
                "email": email,
                "errors": exc.messages(),
            },
            status_code=401,
        )
    response = RedirectResponse(local_return_path(suivant), status_code=303)
    response.set_cookie(
        COOKIE_NAME,
        token["access_token"],
        max_age=token["expires_in"],
        httponly=True,
        secure=COOKIE_SECURE,
        samesite="lax",
    )
    return response


@router.get("/inscription")
def register_page(request: Request) -> Response:
    return templates.TemplateResponse(request, "auth/register.html", {})


@router.post("/inscription")
def register(
    request: Request,
    email: Annotated[str, Form()],
    display_name: Annotated[str, Form()],
    password: Annotated[str, Form()],
) -> Response:
    try:
        api_client.register(
            email=email,
            display_name=display_name,
            password=password,
        )
    except ApiError as exc:
        return templates.TemplateResponse(
            request,
            "auth/register.html",
            {
                "email": email,
                "display_name": display_name,
                "errors": exc.messages(),
            },
            status_code=exc.status_code,
        )
    return RedirectResponse("/connexion?inscription=ok", status_code=303)


@router.post("/deconnexion")
def logout() -> Response:
    response = RedirectResponse("/items", status_code=303)
    response.delete_cookie(COOKIE_NAME, httponly=True, secure=COOKIE_SECURE, samesite="lax")
    return response
