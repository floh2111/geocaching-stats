"""Daten abholen (stündlich, nur lesend)."""

from __future__ import annotations

from datetime import timedelta
import logging

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers import config_entry_oauth2_flow
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed

from .const import API_BASE, CONF_CACHE_CODES, DOMAIN, UPDATE_INTERVAL_MINUTES

_LOGGER = logging.getLogger(__name__)

# Felder laut öffentlichem Swagger (Geocache / User); vor Nutzung gegen echte API prüfen
CACHE_FIELDS = "referenceCode,name,favoritePoints,findCount,dnfCount,placedDate"
USER_FIELDS = "referenceCode,username,findCount,hideCount,favoritePoints,awardedFavoritePoints,souvenirCount"


class GeocachingCoordinator(DataUpdateCoordinator[dict]):
    def __init__(
        self,
        hass: HomeAssistant,
        entry: ConfigEntry,
        session: config_entry_oauth2_flow.OAuth2Session,
    ) -> None:
        super().__init__(
            hass,
            _LOGGER,
            name=DOMAIN,
            update_interval=timedelta(minutes=UPDATE_INTERVAL_MINUTES),
        )
        self.entry = entry
        self.session = session

    async def _get(self, path: str, params: dict | None = None):
        resp = await self.session.async_request(
            "get", f"{API_BASE}{path}", params=params
        )
        resp.raise_for_status()
        return await resp.json()

    async def _async_update_data(self) -> dict:
        try:
            user = await self._get("/users/me", {"fields": USER_FIELDS})
            caches = {}
            for code in self.entry.options.get(CONF_CACHE_CODES, []):
                caches[code] = await self._get(
                    f"/geocaches/{code}", {"fields": CACHE_FIELDS}
                )
        except Exception as err:  # noqa: BLE001
            raise UpdateFailed(str(err)) from err
        return {"user": user, "caches": caches}
