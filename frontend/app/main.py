from urllib.parse import urlencode

from fastapi import FastAPI, Request
from fastapi.responses import RedirectResponse, Response
from fastapi.staticfiles import StaticFiles

from app.api_client import ApiError, api_client
from app.auth import COOKIE_NAME
from app.routers import auth, items, profile, reservations
from app.templating import TEMPLATE_DIRECTORY, templates

app = FastAPI(title="GearShare")
app.mount(
    "/static",
    StaticFiles(directory=str(TEMPLATE_DIRECTORY.parent / "static")),
    name="static",
)


@app.exception_handler(ApiError)
def handle_api_error(request: Request, exc: ApiError) -> Response:
    if exc.status_code == 401:
        target = "/connexion"
        if request.method == "GET":
            target += "?" + urlencode({"suivant": request.url.path})
        response = RedirectResponse(target, status_code=303)
        response.delete_cookie(COOKIE_NAME)
        return response
    status_code = exc.status_code if exc.status_code in (403, 404, 409, 422, 503) else 502
    return templates.TemplateResponse(
        request,
        "erreur.html",
        {"message": "; ".join(exc.messages())},
        status_code=status_code,
    )


@app.get("/")
def home() -> Response:
    return RedirectResponse("/items", status_code=303)


@app.on_event("shutdown")
def close_api_client() -> None:
    api_client.close()


app.include_router(auth.router)
app.include_router(items.router)
app.include_router(profile.router)
app.include_router(reservations.router)
