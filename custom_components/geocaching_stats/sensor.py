"""Sensoren: Kontosummen und je Cache Favoriten/Funde/DNFs."""

from __future__ import annotations

from homeassistant.components.sensor import SensorEntity, SensorStateClass
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import DOMAIN
from .coordinator import GeocachingCoordinator

USER_SENSORS = {
    "findCount": "Funde",
    "hideCount": "Versteckte Caches",
    "favoritePoints": "Favoritenpunkte (verfügbar)",
    "awardedFavoritePoints": "Vergebene Favoritenpunkte",
    "souvenirCount": "Souvenirs",
}
CACHE_SENSORS = {
    "favoritePoints": "Favoritenpunkte",
    "findCount": "Funde",
    "dnfCount": "DNFs",
}


async def async_setup_entry(
    hass: HomeAssistant, entry: ConfigEntry, async_add_entities: AddEntitiesCallback
) -> None:
    coordinator: GeocachingCoordinator = hass.data[DOMAIN][entry.entry_id]
    entities: list[SensorEntity] = [
        GcSensor(coordinator, "user", None, key, name)
        for key, name in USER_SENSORS.items()
    ]
    for code in coordinator.data["caches"]:
        entities += [
            GcSensor(coordinator, "cache", code, key, name)
            for key, name in CACHE_SENSORS.items()
        ]
    async_add_entities(entities)


class GcSensor(CoordinatorEntity[GeocachingCoordinator], SensorEntity):
    _attr_state_class = SensorStateClass.TOTAL_INCREASING

    def __init__(self, coordinator, kind, code, key, name) -> None:
        super().__init__(coordinator)
        self._kind, self._code, self._key = kind, code, key
        scope = "Konto" if kind == "user" else code
        self._attr_name = f"Geocaching {scope} {name}"
        self._attr_unique_id = f"{coordinator.entry.entry_id}_{scope}_{key}"
        # Favoritenpunkte können sinken -> kein TOTAL_INCREASING
        if key == "favoritePoints":
            self._attr_state_class = SensorStateClass.MEASUREMENT

    @property
    def native_value(self):
        data = self.coordinator.data
        src = data["user"] if self._kind == "user" else data["caches"].get(self._code)
        return None if src is None else src.get(self._key)
