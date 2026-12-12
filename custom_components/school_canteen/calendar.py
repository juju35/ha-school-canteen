"""Canteen menus as a calendar: one all-day event per day with a lunch."""

from __future__ import annotations

from datetime import datetime, timedelta

from homeassistant.components.calendar import CalendarEntity, CalendarEvent
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.translation import async_get_translations
from homeassistant.util import dt as dt_util

from .api import Meal
from .const import COURSES, DOMAIN
from .coordinator import CanteenConfigEntry, CanteenCoordinator
from .entity import CanteenEntity


async def async_setup_entry(
    hass: HomeAssistant, entry: CanteenConfigEntry, async_add_entities: AddEntitiesCallback
) -> None:
    async_add_entities([MenuCalendar(entry.runtime_data)])


class MenuCalendar(CanteenEntity, CalendarEntity):
    """Every published lunch, the main course as title and every course in the description."""

    def __init__(self, coordinator: CanteenCoordinator) -> None:
        super().__init__(coordinator, "menu")
        self._course_names: dict[str, str] = {}

    async def async_added_to_hass(self) -> None:
        """Course names in the language of Home Assistant, for the event descriptions."""
        await super().async_added_to_hass()
        translations = await async_get_translations(self.hass, self.hass.config.language, "entity", [DOMAIN])
        prefix = f"component.{DOMAIN}.entity.sensor.today.state_attributes"
        self._course_names = {course: translations.get(f"{prefix}.{course}.name", course) for course in COURSES}

    def _event(self, meal: Meal) -> CalendarEvent:
        # French puts a space before the colon.
        colon = " :" if self.hass.config.language.startswith("fr") else ":"
        lines = [
            f"{self._course_names.get(course, course)}{colon} {text}"
            for course in COURSES
            if (text := self.dish(meal, course))
        ]
        if meal.day_comment:
            lines.append(meal.day_comment)
        return CalendarEvent(
            start=meal.day,
            end=meal.day + timedelta(days=1),
            summary=self.dish(meal, "main") or self.dish(meal, "starter") or "",
            description="\n".join(lines),
            uid=f"{self.unique_id}-{meal.day.isoformat()}",
        )

    def _served(self) -> list[Meal]:
        data = self.coordinator.data
        return [meal for _, meal in sorted(data.meals.items()) if meal.served] if data else []

    @property
    def event(self) -> CalendarEvent | None:
        """Today's lunch, else the next one."""
        today = dt_util.now().date()
        meal = next((meal for meal in self._served() if meal.day >= today), None)
        return self._event(meal) if meal else None

    async def async_get_events(
        self, hass: HomeAssistant, start_date: datetime, end_date: datetime
    ) -> list[CalendarEvent]:
        events = []
        for meal in self._served():
            day_start = dt_util.start_of_local_day(meal.day)
            if day_start < end_date and day_start + timedelta(days=1) > start_date:
                events.append(self._event(meal))
        return events
