from decimal import Decimal

from app.core.security import create_access_token
from app.models.item import Item
from app.models.tag import Tag


def _create_item(client, user_id: int, title: str = "Vélo de ville") -> dict:
    client.headers["Authorization"] = f"Bearer {create_access_token(user_id)}"
    response = client.post(
        "/items",
        json={
            "titre": title,
            "description": "Un objet utile",
            "tarif_jour": "8.50",
            "disponible": True,
            "tags": ["Velo", "urbain"],
        },
    )
    assert response.status_code == 201, response.text
    return response.json()


def test_catalog_is_public_and_item_creation_uses_token_identity(client, alice, bob) -> None:
    assert client.get("/items").status_code == 200
    assert client.post(
        "/items",
        json={"titre": "Vélo", "tarif_jour": 8},
    ).status_code == 401

    client.headers["Authorization"] = f"Bearer {create_access_token(alice.id)}"
    created = client.post(
        "/items",
        json={
            "titre": "Perceuse",
            "tarif_jour": "5.00",
            "owner_id": bob.id,
        },
    )

    assert created.status_code == 422
    created = _create_item(client, alice.id)
    assert created["owner_id"] == alice.id
    assert created["owner"]["display_name"] == "Alice"
    assert {tag["label"] for tag in created["tags"]} == {"velo", "urbain"}
    assert "email" not in created["owner"]
    assert "password_hash" not in created["owner"]


def test_items_filter_and_patch_preserve_unset_fields(client, alice) -> None:
    first = _create_item(client, alice.id)
    client.headers["Authorization"] = f"Bearer {create_access_token(alice.id)}"
    second_response = client.post(
        "/items",
        json={
            "titre": "Casque",
            "tarif_jour": "4.00",
            "disponible": False,
            "tags": [],
        },
    )
    assert second_response.status_code == 201

    assert [item["id"] for item in client.get("/items?q=VÉLO").json()] == [first["id"]]
    assert [item["titre"] for item in client.get("/items?disponible=false").json()] == ["Casque"]
    assert client.get("/items?limit=101").status_code == 422

    patched = client.patch(
        f"/items/{first['id']}",
        json={"titre": "Vélo cargo"},
    )
    assert patched.status_code == 200
    assert patched.json()["tarif_jour"] == "8.50"
    assert patched.json()["description"] == "Un objet utile"
    assert client.patch(f"/items/{first['id']}", json={"titre": None}).status_code == 422


def test_catalog_filters_by_tag_and_inclusive_price_range(client, alice) -> None:
    tagged_item = _create_item(client, alice.id, "Vélo")
    client.headers["Authorization"] = f"Bearer {create_access_token(alice.id)}"
    available_item = client.post(
        "/items",
        json={
            "titre": "Ballon",
            "tarif_jour": "12.00",
            "disponible": True,
            "tags": ["sport"],
        },
    ).json()
    unavailable_item = client.post(
        "/items",
        json={
            "titre": "Raquette",
            "tarif_jour": "18.00",
            "disponible": False,
            "tags": ["sport"],
        },
    ).json()

    options = client.get("/items/filters")
    assert options.status_code == 200
    assert options.json()["tags"] == ["sport", "urbain", "velo"]
    assert Decimal(options.json()["maximum_available_price"]) == Decimal("12.00")

    exact_price = client.get("/items?tag=sport&prix_min=12&prix_max=12")
    assert [item["id"] for item in exact_price.json()] == [available_item["id"]]

    price_range = client.get("/items?tag=sport&prix_min=12&prix_max=18")
    assert {item["id"] for item in price_range.json()} == {
        available_item["id"],
        unavailable_item["id"],
    }
    assert client.get("/items?tag=velo").json()[0]["id"] == tagged_item["id"]
    assert client.get("/items?prix_min=-1").status_code == 422


def test_only_owner_can_update_or_delete_item(client, alice, bob) -> None:
    item = _create_item(client, alice.id)
    client.headers["Authorization"] = f"Bearer {create_access_token(bob.id)}"

    assert client.patch(
        f"/items/{item['id']}",
        json={"titre": "Usurpé"},
    ).status_code == 403
    assert client.delete(f"/items/{item['id']}").status_code == 403
    assert client.get(f"/items/{item['id']}").status_code == 200


def test_member_can_list_only_their_own_items(client, alice, bob) -> None:
    alice_item = _create_item(client, alice.id, "Matériel Alice")
    _create_item(client, bob.id, "Matériel Bob")

    client.headers["Authorization"] = f"Bearer {create_access_token(alice.id)}"
    response = client.get("/items/me")

    assert response.status_code == 200
    assert [item["id"] for item in response.json()] == [alice_item["id"]]
    assert response.json()[0]["titre"] == "Matériel Alice"
    client.headers.pop("Authorization")
    assert client.get("/items/me").status_code == 401


def test_missing_item_and_delete_response(client, alice) -> None:
    client.headers["Authorization"] = f"Bearer {create_access_token(alice.id)}"
    assert client.get("/items/999").status_code == 404
    item = _create_item(client, alice.id)

    deleted = client.delete(f"/items/{item['id']}")

    assert deleted.status_code == 204
    assert deleted.content == b""
    assert client.delete(f"/items/{item['id']}").status_code == 404


def test_item_database_constraints(db, alice) -> None:
    item = Item(
        owner_id=alice.id,
        titre="Objet",
        tarif_jour=Decimal("3.00"),
        disponible=True,
    )
    db.add(item)
    db.flush()
    tag = Tag(label="sport")
    db.add(tag)
    db.flush()
    item.tags.append(tag)
    db.flush()

    assert item.tags[0].label == "sport"
