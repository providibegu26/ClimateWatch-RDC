"""Client NASA POWER Daily Point API : timeout, retries, backoff, contrôle HTTP."""
from __future__ import annotations

import logging
import time
from typing import Any

import requests

from ingestion.settings import load_parameters

log = logging.getLogger("climatewatch.nasa_power")


class PowerAPIError(RuntimeError):
    pass


def fetch_city(latitude: float, longitude: float, start: str, end: str, session: requests.Session | None = None) -> dict[str, Any]:
    cfg = load_parameters()
    api = cfg["api"]
    params = {
        "parameters": ",".join(cfg["parameters"].keys()),
        "community": api["community"],
        "longitude": longitude,
        "latitude": latitude,
        "start": start,
        "end": end,
        "format": api["format"],
        "time-standard": api["time_standard"],
    }
    sess = session or requests.Session()
    last_error: Exception | None = None
    for attempt in range(1, api["max_retries"] + 1):
        try:
            response = sess.get(api["base_url"], params=params, timeout=api["timeout_seconds"])
            if response.status_code in {429, 500, 502, 503, 504}:
                raise PowerAPIError(f"HTTP {response.status_code} transitoire")
            if response.status_code != 200:
                raise PowerAPIError(f"HTTP {response.status_code}: {response.text[:300]}")
            payload = response.json()
            if "properties" not in payload or "parameter" not in payload["properties"]:
                raise PowerAPIError("Réponse POWER sans bloc properties.parameter")
            return payload
        except (requests.Timeout, requests.ConnectionError, PowerAPIError, ValueError) as exc:
            last_error = exc
            wait = api["backoff_seconds"] ** attempt
            log.warning("Tentative %s/%s échouée (%s). Nouvel essai dans %ss", attempt, api["max_retries"], exc, wait)
            time.sleep(wait)
    raise PowerAPIError(f"Échec définitif NASA POWER après retries : {last_error}")
