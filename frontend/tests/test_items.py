import re
from decimal import Decimal

from fastapi.testclient import TestClient

from app.api_client import api_client
from app.main import app


def test_catalog_displays_filter_options_and_keeps_selected_values(monkeypatch) -> None:
    def filter_options() -> dict:
        return {
            "tags": ["sport", "velo"],
            "maximum_available_price": "10.00",
        }

    def list_items(**filters) -> list:
        assert filters == {
            "q": "perceuse",
            "disponible": None,
            "tag": "sport",
            "prix_min": Decimal("0"),
            "prix_max": Decimal("10"),
            "skip": 0,
            "token": None,
        }
        return []

    monkeypatch.setattr(api_client, "item_filter_options", filter_options)
    monkeypatch.setattr(api_client, "list_items", list_items)

    with TestClient(app) as client:
        response = client.get("/items?q=perceuse&tag=sport&prix_min=0&prix_max=10")

    assert response.status_code == 200
    search_form = response.text.index('<form method="get" action="/items" class="catalog-search">')
    filter_panel = response.text.index('<details class="catalog-filter"')
    assert search_form < filter_panel
    assert 'id="q" name="q" value="perceuse"' in response.text
    assert '<input type="hidden" name="q" value="perceuse">' in response.text
    assert 'class="catalog-filter"' in response.text
    assert re.search(r'<details class="catalog-filter"\s+open>', response.text)
    assert 'name="tag"' in response.text
    assert 'value="sport"' in response.text
    assert 'name="prix_min"' in response.text
    assert 'name="prix_max"' in response.text
    assert 'max="10.00"' in response.text
    assert 'id="prix_min_slider"' in response.text
    assert 'id="prix_max_slider"' in response.text
    assert 'aria-label="Curseur du prix minimum"' in response.text
    assert 'aria-label="Curseur du prix maximum"' in response.text
    assert 'value="0"' in response.text
    assert 'value="10"' in response.text
    assert 'src="/static/catalog-filters.js"' in response.text
    assert "curseur va de 0 au tarif" in response.text


def test_catalog_disables_price_range_without_available_items(monkeypatch) -> None:
    monkeypatch.setattr(
        api_client,
        "item_filter_options",
        lambda: {"tags": [], "maximum_available_price": None},
    )
    monkeypatch.setattr(api_client, "list_items", lambda **_filters: [])

    with TestClient(app) as client:
        response = client.get("/items")

    assert response.status_code == 200
    assert re.search(r'<details class="catalog-filter"\s*>', response.text)
    assert 'id="prix_max" name="prix_max" type="number"' in response.text
    assert "disabled" in response.text
    assert "id=\"prix_min_slider\"" not in response.text
    assert "Aucun objet disponible ne permet" in response.text


def test_title_search_does_not_open_filter_panel(monkeypatch) -> None:
    monkeypatch.setattr(
        api_client,
        "item_filter_options",
        lambda: {"tags": [], "maximum_available_price": "10.00"},
    )
    monkeypatch.setattr(api_client, "list_items", lambda **_filters: [])

    with TestClient(app) as client:
        response = client.get("/items?q=perceuse")

    assert response.status_code == 200
    assert re.search(r'<details class="catalog-filter"\s*>', response.text)
    assert 'id="q" name="q" value="perceuse"' in response.text
    assert '<input type="hidden" name="q" value="perceuse">' in response.text
