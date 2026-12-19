import os
from typing import Annotated

from fastapi import Depends, Request

COOKIE_NAME = "access_token"
COOKIE_SECURE = os.environ.get("COOKIE_SECURE", "true").lower() == "true"


def get_token(request: Request) -> str | None:
    return request.cookies.get(COOKIE_NAME)


Token = Annotated[str | None, Depends(get_token)]


def local_return_path(target: str | None) -> str:
    if target and target.startswith("/") and not target.startswith(("//", "/\\")):
        return target
    return "/items"
