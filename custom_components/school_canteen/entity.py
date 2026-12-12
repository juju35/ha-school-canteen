"""Base entity: one service device per followed school."""

from __future__ import annotations

from typing import Any

from homeassistant.helpers.device_registry import DeviceEntryType, DeviceInfo
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .api import Meal
from .const import CITY_LA_ROCHELLE, CITY_RENNES, CITY_TOULOUSE, COURSES, DOMAIN
from .coordinator import CanteenCoordinator
from .larochelle import PORTAL_URL as LA_ROCHELLE_PORTAL_URL
from .toulouse import PORTAL_URL as TOULOUSE_PORTAL_URL

PORTAL_URL = "https://data.rennesmetropole.fr/explore/dataset/menus-cantines/"
# Who publishes the menus of each city, and where.
PUBLISHERS = {
    CITY_RENNES: ("Ville de Rennes", PORTAL_URL),
    CITY_TOULOUSE: ("Ville de Toulouse", TOULOUSE_PORTAL_URL),
    CITY_LA_ROCHELLE: ("Ville de La Rochelle", LA_ROCHELLE_PORTAL_URL),
}


class CanteenEntity(CoordinatorEntity[CanteenCoordinator]):
    """An entity of a followed school, attached to its device."""

    _attr_has_entity_name = True

    def __init__(self, coordinator: CanteenCoordinator, key: str) -> None:
        super().__init__(coordinator)
        entry = coordinator.config_entry
        manufacturer, url = PUBLISHERS.get(coordinator.city, PUBLISHERS[CITY_RENNES])
        self._attr_translation_key = key
        self._attr_unique_id = f"{entry.unique_id or entry.entry_id}_{key}"
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, entry.unique_id or entry.entry_id)},
            name=entry.title,
            manufacturer=manufacturer,
            model="School canteen",
            entry_type=DeviceEntryType.SERVICE,
            configuration_url=url,
        )

    def dish(self, meal: Meal, course: str) -> Any:
        """Text of a course; "snack" is the snack of the chosen kind."""
        if course == "snack":
            course = f"snack_{self.coordinator.snack_kind}"
        return self.dish_text(meal, course)

    def meal_attributes(self, meal: Meal | None) -> dict[str, Any]:
        """Every course of a meal, its labels, and the comments of the day and the week."""
        if meal is None:
            return {"date": None, **dict.fromkeys(COURSES)}
        snack = f"snack_{self.coordinator.snack_kind}"
        labels = {course: dish.labels for course, dish in meal.dishes.items() if dish.labels}
        if snack in labels:
            labels["snack"] = labels[snack]
        return {
            "date": meal.day.isoformat(),
            **{course: self.dish(meal, course) for course in COURSES},
            "snack_kindergarten": self.dish_text(meal, "snack_kindergarten"),
            "snack_elementary": self.dish_text(meal, "snack_elementary"),
            "labels": meal.labels(),
            "course_labels": labels,
            "vegetarian": "vegetarian" in (meal.dishes["main"].labels if "main" in meal.dishes else []),
            "served": meal.served,
            "closed_reason": meal.closed_reason,
            "day_comment": meal.day_comment,
            "week_comment": meal.week_comment,
        }

    @staticmethod
    def dish_text(meal: Meal, course: str) -> str | None:
        dish = meal.dishes.get(course)
        return dish.name if dish else None
