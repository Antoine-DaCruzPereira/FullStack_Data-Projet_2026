import os
from unittest.mock import Mock

import httpx

os.environ.setdefault("API_BASE_URL", "http://backend")

from app.api_client import ApiClient


def test_list_items_omits_unset_optional_filters(monkeypatch) -> None:
    client = ApiClient("http://backend")
    request = Mock(return_value=httpx.Response(200, json=[]))
    monkeypatch.setattr(client._http, "request", request)

    try:
        client.list_items()
    finally:
        client.close()

    assert request.call_args.kwargs["params"] == {"skip": 0, "limit": 20}


def test_list_reservations_omits_unset_item_filter(monkeypatch) -> None:
    client = ApiClient("http://backend")
    request = Mock(return_value=httpx.Response(200, json=[]))
    monkeypatch.setattr(client._http, "request", request)

    try:
        client.list_reservations(token="valid-token")
    finally:
        client.close()

    assert request.call_args.kwargs["params"] == {"skip": 0, "limit": 20}
