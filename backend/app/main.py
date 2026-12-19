from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from app.core.exceptions import (
    AccessDenied,
    BusinessConflict,
    DomainError,
    EmailAlreadyUsed,
    ResourceNotFound,
)
from app.routers import auth, badges, items, reservations, reviews, waitlist

app = FastAPI(title="GearShare API", version="1.0.0")

STATUS_BY_EXCEPTION: dict[type[DomainError], int] = {
    ResourceNotFound: 404,
    BusinessConflict: 409,
    EmailAlreadyUsed: 409,
    AccessDenied: 403,
}


@app.exception_handler(DomainError)
def handle_domain_error(request: Request, exc: DomainError) -> JSONResponse:
    status_code = STATUS_BY_EXCEPTION.get(type(exc), 400)
    return JSONResponse(status_code=status_code, content={"detail": exc.message})


@app.get("/health", tags=["monitoring"])
def health() -> dict[str, str]:
    return {"status": "ok"}


app.include_router(auth.router)
app.include_router(items.router)
app.include_router(reservations.router)
app.include_router(reviews.router)
app.include_router(waitlist.router)
app.include_router(badges.router)
