import os
from datetime import date
from decimal import Decimal
from typing import Any

import httpx


class ApiError(Exception):
    def __init__(self, status_code: int, detail: Any) -> None:
        self.status_code = status_code
        self.detail = detail
        super().__init__(str(detail))

    def messages(self) -> list[str]:
        if isinstance(self.detail, str):
            return [self.detail]
        if isinstance(self.detail, list):
            messages = []
            for error in self.detail:
                if isinstance(error, dict):
                    location = error.get("loc", [])
                    field = str(location[-1]) if location else "requête"
                    message = str(error.get("msg", "Valeur invalide."))
                    messages.append(f"{field} : {message}")
            return messages or ["Les données envoyées sont invalides."]
        return ["Une erreur est survenue."]


class ApiClient:
    def __init__(self, base_url: str) -> None:
        if not base_url:
            raise ValueError("API_BASE_URL doit être configurée.")
        self._http = httpx.Client(base_url=base_url.rstrip("/"), timeout=5.0)

    def close(self) -> None:
        self._http.close()

    def _send(
        self,
        method: str,
        path: str,
        *,
        token: str | None = None,
        **kwargs: Any,
    ) -> Any:
        headers = {"Authorization": f"Bearer {token}"} if token else {}
        try:
            response = self._http.request(method, path, headers=headers, **kwargs)
        except httpx.RequestError as exc:
            raise ApiError(503, "Le service est momentanément indisponible.") from exc
        if response.is_error:
            try:
                body = response.json()
                detail = body.get("detail", body) if isinstance(body, dict) else body
            except ValueError:
                detail = response.text
            raise ApiError(response.status_code, detail)
        if response.status_code == 204:
            return None
        return response.json()

    def list_items(
        self,
        *,
        skip: int = 0,
        limit: int = 20,
        q: str | None = None,
        disponible: bool | None = None,
        tag: str | None = None,
        prix_min: Decimal | None = None,
        prix_max: Decimal | None = None,
        token: str | None = None,
    ) -> list[dict[str, Any]]:
        params: dict[str, int | str | bool] = {"skip": skip, "limit": limit}
        if q:
            params["q"] = q
        if disponible is not None:
            params["disponible"] = disponible
        if tag:
            params["tag"] = tag
        if prix_min is not None:
            params["prix_min"] = format(prix_min, "f")
        if prix_max is not None:
            params["prix_max"] = format(prix_max, "f")
        return self._send(
            "GET",
            "/items",
            token=token,
            params=params,
        )

    def item_filter_options(self) -> dict[str, Any]:
        return self._send("GET", "/items/filters")

    def get_item(self, item_id: int) -> dict[str, Any]:
        return self._send("GET", f"/items/{item_id}")

    def create_item(
        self,
        *,
        token: str | None,
        titre: str,
        description: str | None,
        tarif_jour: str,
        disponible: bool,
        tags: list[str],
    ) -> dict[str, Any]:
        return self._send(
            "POST",
            "/items",
            token=token,
            json={
                "titre": titre,
                "description": description,
                "tarif_jour": tarif_jour,
                "disponible": disponible,
                "tags": tags,
            },
        )

    def update_item(
        self,
        item_id: int,
        *,
        token: str | None,
        payload: dict[str, Any],
    ) -> dict[str, Any]:
        return self._send("PATCH", f"/items/{item_id}", token=token, json=payload)

    def delete_item(self, item_id: int, *, token: str | None) -> None:
        self._send("DELETE", f"/items/{item_id}", token=token)

    def list_reservations(
        self,
        *,
        token: str | None,
        item_id: int | None = None,
        skip: int = 0,
        limit: int = 20,
    ) -> list[dict[str, Any]]:
        params: dict[str, int] = {"skip": skip, "limit": limit}
        if item_id is not None:
            params["item_id"] = item_id
        return self._send(
            "GET",
            "/reservations",
            token=token,
            params=params,
        )

    def list_my_reservations(
        self,
        *,
        token: str | None,
        skip: int = 0,
        limit: int = 20,
    ) -> list[dict[str, Any]]:
        return self._send(
            "GET",
            "/reservations/me",
            token=token,
            params={"skip": skip, "limit": limit},
        )

    def list_my_items(self, *, token: str | None) -> list[dict[str, Any]]:
        return self._send("GET", "/items/me", token=token)

    def create_reservation(
        self,
        *,
        token: str | None,
        item_id: int,
        date_debut: date,
        date_fin: date,
    ) -> dict[str, Any]:
        return self._send(
            "POST",
            "/reservations",
            token=token,
            json={
                "item_id": item_id,
                "date_debut": date_debut.isoformat(),
                "date_fin": date_fin.isoformat(),
            },
        )

    def update_reservation(
        self,
        reservation_id: int,
        *,
        token: str | None,
        statut: str,
    ) -> dict[str, Any]:
        return self._send(
            "PATCH",
            f"/reservations/{reservation_id}",
            token=token,
            json={"statut": statut},
        )

    def list_reviews(self, item_id: int) -> list[dict[str, Any]]:
        return self._send("GET", f"/items/{item_id}/reviews")

    def create_review(
        self,
        reservation_id: int,
        *,
        token: str | None,
        note: int,
        commentaire: str | None,
    ) -> dict[str, Any]:
        return self._send(
            "POST",
            f"/reservations/{reservation_id}/reviews",
            token=token,
            json={"note": note, "commentaire": commentaire},
        )

    def list_waitlist(self, *, token: str | None) -> list[dict[str, Any]]:
        return self._send("GET", "/waitlist/me", token=token)

    def create_waitlist_entry(
        self,
        *,
        token: str | None,
        item_id: int,
        date_debut: date,
        date_fin: date,
    ) -> dict[str, Any]:
        return self._send(
            "POST",
            "/waitlist",
            token=token,
            json={
                "item_id": item_id,
                "date_debut": date_debut.isoformat(),
                "date_fin": date_fin.isoformat(),
            },
        )

    def delete_waitlist_entry(self, entry_id: int, *, token: str | None) -> None:
        self._send("DELETE", f"/waitlist/{entry_id}", token=token)

    def list_badges(self, *, token: str | None) -> list[dict[str, Any]]:
        return self._send("GET", "/badges/me", token=token)

    def register(
        self,
        *,
        email: str,
        password: str,
        display_name: str,
    ) -> dict[str, Any]:
        return self._send(
            "POST",
            "/auth/register",
            json={
                "email": email,
                "password": password,
                "display_name": display_name,
            },
        )

    def login(self, *, email: str, password: str) -> dict[str, Any]:
        return self._send(
            "POST",
            "/auth/login",
            data={"username": email, "password": password},
        )

    def me(self, *, token: str | None) -> dict[str, Any]:
        return self._send("GET", "/auth/me", token=token)


api_base_url = os.environ.get("API_BASE_URL")
if api_base_url is None:
    raise RuntimeError("La variable API_BASE_URL est obligatoire.")

api_client = ApiClient(api_base_url)
