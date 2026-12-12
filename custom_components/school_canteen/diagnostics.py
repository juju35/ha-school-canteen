"""Diagnostics: the followed school, its sector and the meals read (public data, nothing to redact)."""

from __future__ import annotations

from dataclasses import asdict
from typing import Any

from homeassistant.core import HomeAssistant

from .coordinator import CanteenConfigEntry


async def async_get_config_entry_diagnostics(hass: HomeAssistant, entry: CanteenConfigEntry) -> dict[str, Any]:
    """Return diagnostics for a config entry."""
    coordinator = entry.runtime_data
    data = coordinator.data
    return {
        "entry": {"title": entry.title, "data": dict(entry.data), "options": dict(entry.options)},
        "last_update_success": coordinator.last_update_success,
        "snack_kind": coordinator.snack_kind,
        "school": asdict(data.school) if data else None,
        "meals": [
            {**asdict(meal), "day": meal.day.isoformat(), "served": meal.served}
            for _, meal in sorted(data.meals.items())
        ]
        if data
        else [],
    }
