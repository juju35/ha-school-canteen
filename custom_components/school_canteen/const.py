"""Constants for the School Canteen integration."""

from __future__ import annotations

from datetime import timedelta
from typing import Final

DOMAIN: Final = "school_canteen"
VERSION: Final = "1.3.3"

# The Lovelace card served by the integration.
CARD_URL: Final = f"/{DOMAIN}/school-canteen-card.js"
CARD_FILE: Final = "school-canteen-card.js"

# Rennes Métropole open data portal (Opendatasoft, Explore API v2.1).
API_BASE: Final = "https://data.rennesmetropole.fr/api/explore/v2.1/catalog/datasets"
DATASET_MENUS: Final = "menus-cantines"
DATASET_SCHOOLS: Final = "ecoles-rennes"

CONF_CITY: Final = "city"
CITY_RENNES: Final = "rennes"
CITY_TOULOUSE: Final = "toulouse"
CITY_LA_ROCHELLE: Final = "la_rochelle"
# Any other town publishing the national "menus collectifs" format, from the address of its file.
CITY_OTHER: Final = "other"
CITIES: Final = [CITY_RENNES, CITY_TOULOUSE, CITY_LA_ROCHELLE, CITY_OTHER]
# Cities read from a "menus collectifs" file.
SCDL_CITIES: Final = (CITY_LA_ROCHELLE, CITY_OTHER)

CONF_SCHOOL_ID: Final = "school_id"
CONF_SCHOOL_NAME: Final = "school_name"
CONF_SECTOR: Final = "sector"
CONF_KIND: Final = "kind"
CONF_SNACK: Final = "snack"
CONF_CSV_URL: Final = "csv_url"
CONF_RESTAURANT: Final = "restaurant"
CONF_PUBLISHER: Final = "publisher"

KIND_KINDERGARTEN: Final = "kindergarten"
KIND_ELEMENTARY: Final = "elementary"

# Which afternoon snack the "snack" course shows: kindergarten and elementary pupils get different ones.
SNACK_AUTO: Final = "auto"
SNACK_CHOICES: Final = [SNACK_AUTO, KIND_KINDERGARTEN, KIND_ELEMENTARY]

# A source unreachable for this long raises a repair issue (the menus would otherwise silently age).
SOURCE_DOWN_ISSUE_AFTER: Final = timedelta(hours=24)

# The portal is refreshed a few times a month, menus are published weeks ahead.
UPDATE_INTERVAL: Final = timedelta(hours=6)
# Menus read around today: the past ones stay in the calendar for a while.
DAYS_PAST: Final = 14
# Meals listed in the "upcoming" attribute of the next-lunch sensor.
UPCOMING_MEALS: Final = 10

# Courses of a lunch, in serving order, then the afternoon snack.
COURSES: Final = ("starter", "main", "side", "dairy", "dessert", "snack")
