"""Lunch of today and next lunch of the followed school."""

from __future__ import annotations

from datetime import timedelta
from typing import Any

from homeassistant.components.sensor import SensorEntity
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.util import dt as dt_util

from .api import Meal
from .const import UPCOMING_MEALS
from .coordinator import CanteenConfigEntry
from .entity import CanteenEntity

SATURDAY = 5

# A state is at most 255 characters long.
MAX_STATE = 255


async def async_setup_entry(
    hass: HomeAssistant, entry: CanteenConfigEntry, async_add_entities: AddEntitiesCallback
) -> None:
    coordinator = entry.runtime_data
    async_add_entities([TodaySensor(coordinator, "today"), NextSensor(coordinator, "next")])


def _state(text: str | None) -> str | None:
    if text and len(text) > MAX_STATE:
        return text[: MAX_STATE - 1] + "…"
    return text


class _MealSensor(CanteenEntity, SensorEntity):
    """State: the main course of a meal; attributes: every course."""

    # The upcoming meals change every day: kept out of the history.
    _unrecorded_attributes = frozenset({"upcoming", "course_labels"})

    def _meal(self) -> Meal | None:
        raise NotImplementedError

    @property
    def native_value(self) -> str | None:
        meal = self._meal()
        if meal is None or not meal.served:
            return None
        return _state(self.dish(meal, "main") or self.dish(meal, "starter"))

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        return self.meal_attributes(self._meal())


class TodaySensor(_MealSensor):
    """Today's lunch (unknown on days without lunch, with the reason in ``closed_reason``).

    The ``week`` attribute holds Monday to Friday of the school week (the coming one on weekends), for the card.
    """

    _unrecorded_attributes = frozenset({"upcoming", "course_labels", "week"})

    def _meal(self) -> Meal | None:
        data = self.coordinator.data
        return data.meal(dt_util.now().date()) if data else None

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        attributes = self.meal_attributes(self._meal())
        data = self.coordinator.data
        today = dt_util.now().date()
        if attributes["date"] is None:
            # No menu for today (weekend, nothing published): the day itself, for the card.
            attributes.update(date=today.isoformat(), served=False, closed_reason=None)
        # Saturday and Sunday show the coming week.
        monday = today - timedelta(days=today.weekday()) + timedelta(weeks=today.weekday() >= SATURDAY)
        attributes["week"] = []
        for offset in range(5):
            day = monday + timedelta(days=offset)
            meal = data.meal(day) if data else None
            entry = {key: value for key, value in self.meal_attributes(meal).items() if key != "course_labels"}
            entry["date"] = day.isoformat()
            if meal is None:
                entry.update(served=False, closed_reason=None)
            attributes["week"].append(entry)
        return attributes


class NextSensor(_MealSensor):
    """The next day with a lunch after today, and the ones after it."""

    def _meal(self) -> Meal | None:
        data = self.coordinator.data
        meals = data.served_after(dt_util.now().date()) if data else []
        return meals[0] if meals else None

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        data = self.coordinator.data
        meals = data.served_after(dt_util.now().date())[:UPCOMING_MEALS] if data else []
        attributes = self.meal_attributes(meals[0] if meals else None)
        attributes["upcoming"] = [
            {key: value for key, value in self.meal_attributes(meal).items() if key != "course_labels"}
            for meal in meals
        ]
        return attributes
