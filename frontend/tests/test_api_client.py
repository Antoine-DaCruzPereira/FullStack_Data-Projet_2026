import os
from decimal import Decimal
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


def test_list_items_sends_tag_and_price_filters(monkeypatch) -> None:
    client = ApiClient("http://backend")
    request = Mock(return_value=httpx.Response(200, json=[]))
    monkeypatch.setattr(client._http, "request", request)

    try:
        client.list_items(
            tag="sport",
            prix_min=Decimal("0"),
            prix_max=Decimal("12.50"),
        )
    finally:
        client.close()

    assert request.call_args.kwargs["params"] == {
        "skip": 0,
        "limit": 20,
        "tag": "sport",
        "prix_min": "0",
        "prix_max": "12.50",
    }


def test_item_filter_options_uses_catalog_endpoint(monkeypatch) -> None:
    client = ApiClient("http://backend")
    request = Mock(return_value=httpx.Response(200, json={"tags": [], "maximum_available_price": None}))
    monkeypatch.setattr(client._http, "request", request)

    try:
        assert client.item_filter_options() == {
            "tags": [],
            "maximum_available_price": None,
        }
    finally:
        client.close()

    assert request.call_args.args == ("GET", "/items/filters")


def test_list_reservations_omits_unset_item_filter(monkeypatch) -> None:
    client = ApiClient("http://backend")
    request = Mock(return_value=httpx.Response(200, json=[]))
    monkeypatch.setattr(client._http, "request", request)

    try:
        client.list_reservations(token="valid-token")
    finally:
        client.close()

    assert request.call_args.kwargs["params"] == {"skip": 0, "limit": 20}


def test_list_my_reservations_uses_borrower_only_endpoint(monkeypatch) -> None:
    client = ApiClient("http://backend")
    request = Mock(return_value=httpx.Response(200, json=[]))
    monkeypatch.setattr(client._http, "request", request)

    try:
        client.list_my_reservations(token="valid-token")
    finally:
        client.close()

    assert request.call_args.args == ("GET", "/reservations/me")
    assert request.call_args.kwargs["headers"] == {
        "Authorization": "Bearer valid-token"
    }
    assert request.call_args.kwargs["params"] == {"skip": 0, "limit": 20}
