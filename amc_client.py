"""Thin client for the official AMC Theatres API (https://developers.amctheatres.com).

Requires a vendor key, sent in the ``X-AMC-Vendor-Key`` header.
Collections use a HAL-style envelope: ``_embedded`` holds the items and
``_links.next.href`` points to the next page.
"""

from __future__ import annotations

from datetime import date
from typing import Any

import requests

BASE_URL = "https://api.amctheatres.com"


class AMCAPIError(RuntimeError):
    pass


class AMCClient:
    def __init__(self, vendor_key: str, timeout: float = 20.0):
        if not vendor_key:
            raise ValueError("An AMC vendor key is required for live data.")
        self.session = requests.Session()
        self.session.headers.update(
            {"X-AMC-Vendor-Key": vendor_key, "Accept": "application/json"}
        )
        self.timeout = timeout

    def _get(self, url: str, params: dict | None = None) -> dict[str, Any] | None:
        if url.startswith("/"):
            url = BASE_URL + url
        resp = self.session.get(url, params=params, timeout=self.timeout)
        if resp.status_code == 404:
            return None  # e.g. no showtimes for that theatre/date
        if resp.status_code in (401, 403):
            raise AMCAPIError(
                "AMC rejected the vendor key (HTTP %s). Check AMC_VENDOR_KEY." % resp.status_code
            )
        if not resp.ok:
            raise AMCAPIError(f"AMC API error {resp.status_code}: {resp.text[:300]}")
        return resp.json()

    def _get_all(self, path: str, embedded_key: str, page_size: int = 100) -> list[dict]:
        items: list[dict] = []
        data = self._get(path, params={"page-size": page_size, "page-number": 1})
        while data:
            items.extend((data.get("_embedded") or {}).get(embedded_key, []))
            nxt = ((data.get("_links") or {}).get("next") or {}).get("href")
            data = self._get(nxt) if nxt else None
        return items

    def theatres(self) -> list[dict]:
        """All active AMC theatres (a few hundred records)."""
        return self._get_all("/v2/theatres", "theatres")

    def showtimes(self, theatre_id: int | str, day: date) -> list[dict]:
        """All showtimes for a theatre on a date. AMC's date format is M-D-YYYY."""
        d = f"{day.month}-{day.day}-{day.year}"
        return self._get_all(f"/v2/theatres/{theatre_id}/showtimes/{d}", "showtimes")
