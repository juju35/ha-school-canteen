# ha-school-canteen

<!-- ha-marketplace:exclude-start -->
[![Marketplace](https://img.shields.io/badge/Marketplace-Custom-41BDF5.svg)](https://www.home-assistant.io/integrations/marketplace/)
[![HACS Validation](https://github.com/juju35/ha-school-canteen/actions/workflows/hacs.yml/badge.svg)](https://github.com/juju35/ha-school-canteen/actions/workflows/hacs.yml)
[![Validate](https://github.com/juju35/ha-school-canteen/actions/workflows/validate.yml/badge.svg)](https://github.com/juju35/ha-school-canteen/actions/workflows/validate.yml)
[![Lint](https://github.com/juju35/ha-school-canteen/actions/workflows/lint.yml/badge.svg)](https://github.com/juju35/ha-school-canteen/actions/workflows/lint.yml)
[![Release](https://img.shields.io/github/v/release/juju35/ha-school-canteen)](https://github.com/juju35/ha-school-canteen/releases/latest)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://github.com/juju35/ha-school-canteen/blob/main/LICENSE)
[![Buy Me a Coffee](https://img.shields.io/badge/Buy%20Me%20a%20Coffee-FFDD00?logo=buymeacoffee&logoColor=black)](https://buymeacoffee.com/julienstep9)
<!-- ha-marketplace:exclude-end -->

<p align="center"><img src="https://raw.githubusercontent.com/juju35/ha-school-canteen/main/custom_components/school_canteen/brand/icon.png" alt="School Canteen" width="120"></p>

<p align="center">💛 <b>Free and open source.</b> Support my work with a coffee or a <a href="https://github.com/juju35/ha-school-canteen">star on GitHub ⭐</a><br>
<a href="https://buymeacoffee.com/julienstep9"><img src="https://cdn.buymeacoffee.com/buttons/v2/default-yellow.png" alt="Buy Me a Coffee" height="36"></a></p>

Home Assistant integration that brings the **school canteen menus** of a school into Home Assistant:
today's lunch, the next lunch and a calendar of every published menu, with the organic, local and
vegetarian labels of each course, plus a **Lovelace card** that shows today's and tomorrow's lunch side by side.

Supported cities (France), from their open data portals:

| City | What you follow | Source |
|------|-----------------|--------|
| Rennes | one public kindergarten or elementary school | [Rennes Métropole open data](https://data.rennesmetropole.fr/explore/dataset/menus-cantines/) |
| Toulouse | the kindergarten or the elementary menu, the same for every school of the city | [Toulouse Métropole open data](https://data.toulouse-metropole.fr/explore/dataset/menus/) |
| La Rochelle | one school kitchen, for its kindergarten or its elementary pupils | [La Rochelle agglomeration open data](https://opendata.agglo-larochelle.fr/visualisation/information/?id=792b913c-e098-4215-b4d5-d987f8b50e85) |
| Any other town | one school kitchen, from the town's file in the national [`menus collectifs`](https://schema.data.gouv.fr/scdl/menus-collectifs/) format | the address of the town's CSV file |

You pick the city, then the school (or menu) to follow; add the integration once per school.

[![Open your Home Assistant instance and open a repository inside the Marketplace.](https://my.home-assistant.io/badges/hacs_repository.svg)](https://my.home-assistant.io/redirect/marketplace_repository/?owner=juju35&repository=ha-school-canteen&category=integration)

## Features

- Choice of the city, then of the school among every public kindergarten and elementary school of Rennes, the kindergarten or elementary menu of Toulouse, or a school kitchen of La Rochelle or of any town publishing the national `menus collectifs` format
- `sensor` **Today's lunch**: the main course as state, every course as attributes
- `sensor` **Next lunch**: the next day with a lunch (skips weekends, holidays and public holidays), plus the next 10 lunches
- `calendar` **Canteen menu**: one all-day event per lunch, the main course as title and every course in the description
- **School Canteen card** (`custom:school-canteen-card`) and its **mini card**, served by the integration and added to the dashboard resources on their own: today's and tomorrow's lunch side by side, the week strip and the week grid
- Labels of each course (organic, local, French meat, sustainable, vegetarian, EU-funded…)
- Afternoon snack of kindergarten or elementary pupils, picked from the school type or forced in the options
- The school's supply sector is read again at each update, so a sector change at the start of a school year is followed
- Diagnostics (public data only, nothing to redact)
- English, French, German, Spanish, Serbian (Cyrillic and Latin), Italian, Dutch, Portuguese (European and Brazilian), Polish, Romanian, Danish, Swedish, Bulgarian, Russian, Ukrainian, Hungarian, Slovak, Czech, Slovenian, Latvian and Greek

## Screenshots

Today's and tomorrow's lunch side by side, with the labels of each meal, and the week below (today in orange, the next lunch in blue).

| Light | Dark |
|---|---|
| <img src="https://raw.githubusercontent.com/juju35/ha-school-canteen/main/screenshots/card.png" alt="School Canteen card" width="400"> | <img src="https://raw.githubusercontent.com/juju35/ha-school-canteen/main/screenshots/card-dark.png" alt="School Canteen card, dark theme" width="400"> |

**Week grid**: a click on *Week grid* shows every course of the week; a click anywhere else folds it back.

| Light | Dark |
|---|---|
| <img src="https://raw.githubusercontent.com/juju35/ha-school-canteen/main/screenshots/card-week.png" alt="Week grid" width="400"> | <img src="https://raw.githubusercontent.com/juju35/ha-school-canteen/main/screenshots/card-week-dark.png" alt="Week grid, dark theme" width="400"> |

**Day without lunch** (holiday, public holiday, training day): the reason published with the menu, and the next lunch beside it.

| Light | Dark |
|---|---|
| <img src="https://raw.githubusercontent.com/juju35/ha-school-canteen/main/screenshots/card-no-lunch.png" alt="Day without lunch" width="400"> | <img src="https://raw.githubusercontent.com/juju35/ha-school-canteen/main/screenshots/card-no-lunch-dark.png" alt="Day without lunch, dark theme" width="400"> |

**Holidays**: "Tomorrow" is only the day after today. When the next lunch is later (holidays, public holiday, Friday), its column shows its own day, with the date when it is a week away or more.

**Weekend**: on Saturday and Sunday the two columns show Monday's and Tuesday's lunch, and the strip the coming week.

| Light | Dark |
|---|---|
| <img src="https://raw.githubusercontent.com/juju35/ha-school-canteen/main/screenshots/card-weekend.png" alt="Weekend: Monday and Tuesday" width="400"> | <img src="https://raw.githubusercontent.com/juju35/ha-school-canteen/main/screenshots/card-weekend-dark.png" alt="Weekend, dark theme" width="400"> |

**Narrow card**: the two days stack.

| Light | Dark |
|---|---|
| <img src="https://raw.githubusercontent.com/juju35/ha-school-canteen/main/screenshots/narrow.png" alt="Narrow card" width="280"> | <img src="https://raw.githubusercontent.com/juju35/ha-school-canteen/main/screenshots/narrow-dark.png" alt="Narrow card, dark theme" width="280"> |

**Mini card**: today's and the next day's main course in the header; the button at the top right opens the full card, a click elsewhere folds it back.

| Light | Dark |
|---|---|
| <img src="https://raw.githubusercontent.com/juju35/ha-school-canteen/main/screenshots/mini.png" alt="Mini card" width="400"> | <img src="https://raw.githubusercontent.com/juju35/ha-school-canteen/main/screenshots/mini-dark.png" alt="Mini card, dark theme" width="400"> |
| <img src="https://raw.githubusercontent.com/juju35/ha-school-canteen/main/screenshots/mini-zoom.png" alt="Mini card opened" width="400"> | <img src="https://raw.githubusercontent.com/juju35/ha-school-canteen/main/screenshots/mini-zoom-dark.png" alt="Mini card opened, dark theme" width="400"> |

**Animation**: the header shows the self-service counter; with a lunch, the dishes are behind the glass and steam rises from the pot (still with *reduce motion*), without one the shutter is down. The scene turns to night with a dark theme.

| Light | Dark |
|---|---|
| <img src="https://raw.githubusercontent.com/juju35/ha-school-canteen/main/screenshots/steam.gif" alt="Steam animation" width="400"> | <img src="https://raw.githubusercontent.com/juju35/ha-school-canteen/main/screenshots/steam-dark.gif" alt="Steam animation, dark theme" width="400"> |

## Prerequisites

- Home Assistant 2025.8 or later
- Internet access to `data.rennesmetropole.fr`

<!-- ha-marketplace:exclude-start -->
## Installation

### Via the Marketplace (recommended)

Click the button below to add the repository directly:

[![Add to the Marketplace](https://my.home-assistant.io/badges/hacs_repository.svg)](https://my.home-assistant.io/redirect/marketplace_repository/?owner=juju35&repository=ha-school-canteen&category=integration)

Then click **Install** and restart Home Assistant.

Or manually:

1. Open **Settings → Marketplace → Add from link** (top right; this needs a GitHub account connected)
2. Add `https://github.com/juju35/ha-school-canteen` — Type: **Integration**
3. Open **School Canteen** and click **Install**
4. Restart Home Assistant

### Manual

Copy `custom_components/school_canteen/` to `/config/custom_components/school_canteen/`, then restart Home Assistant.
<!-- ha-marketplace:exclude-end -->

## Configuration

[![Add integration](https://my.home-assistant.io/badges/config_flow_start.svg)](https://my.home-assistant.io/redirect/config_flow_start/?domain=school_canteen)

**Settings → Devices & services → Add integration → School Canteen**, then pick the school in the list.
Schools already followed are left out of the list. Add the integration again to follow another school.

### Options

| Option | Values | Default |
|---|---|---|
| Afternoon snack | `auto`, `kindergarten`, `elementary` | `auto`: the snack of the school type (kindergarten for a kindergarten, elementary otherwise) |

Kindergarten and elementary pupils get different afternoon snacks; a primary school serves both, so
pick the one of your child. Both stay available in the `snack_kindergarten` and `snack_elementary` attributes.

## Entities

One device per followed school, with three entities.

### Sensors: Today's lunch, Next lunch

| | |
|---|---|
| `state` | the main course (`unknown` on a day without lunch) |
| `date` | day of the lunch (*Today's lunch*: today, even without a menu) |
| `starter`, `main`, `side`, `dairy`, `dessert`, `snack` | each course (`snack`: the one picked in the options) |
| `snack_kindergarten`, `snack_elementary` | both afternoon snacks |
| `labels` | labels of the lunch: `organic`, `local`, `french_meat`, `sustainable`, `vegetarian`, `seasonal`, `eu_dairy`, `eu_fruit_vegetable` (unknown codes in lower case) |
| `course_labels` | labels per course (not recorded in the history) |
| `vegetarian` | `true` when the main course is vegetarian |
| `served` | `false` on a day without lunch |
| `closed_reason` | the reason given for a day without lunch (`Férié`, `Vacances`…): the word the portal puts in every course, else the day comment |
| `day_comment`, `week_comment` | comments published with the menu |
| `upcoming` | *Next lunch only*: the next 10 lunches with the same fields (not recorded in the history) |

Today's lunch and the next lunch move at midnight; the menus are downloaded every 6 hours.

### Calendar: Canteen menu

Every published lunch from two weeks ago on, as an all-day event: the main course as title, every
course in the description. Use it in any calendar card, or in a template:

```yaml
type: markdown
content: >-
  {% set lunch = states.sensor.ecole_maternelle_carle_bahon_next_lunch %}
  **{{ lunch.attributes.date | as_datetime | as_timestamp | timestamp_custom('%A %d/%m') }}**:
  {{ lunch.attributes.starter }}, {{ lunch.state }}, {{ lunch.attributes.dessert }}
```

## Card

The integration serves the card and adds it to **Settings → Dashboards → Resources** (`/school_canteen/school-canteen-card.js`); with dashboard resources in YAML mode it is loaded on every page instead. There is nothing to copy to `/local/community/`.

Add it from the card picker (**School Canteen** or **School Canteen (mini)**), or in YAML:

```yaml
type: custom:school-canteen-card
entity: sensor.ecole_maternelle_carle_bahon_today_s_lunch
```

```yaml
type: custom:school-canteen-mini-card
entity: sensor.ecole_maternelle_carle_bahon_today_s_lunch
```

| Option | Card | Default | Description |
|---|---|---|---|
| `entity` | both | first school | The **Today's lunch** sensor of the school; the **Next lunch** sensor of the same device is found on its own |
| `next_entity` | both | found on the device | The **Next lunch** sensor, to override it (YAML only) |
| `title` | both | `Canteen` | Title of the header |
| `show_week` | both | `true` | The week strip and the week grid under the two days |
| `show_snack` | both | `true` | The afternoon snack in the courses |
| `illustration_theme` | both | `auto` | `auto` (night scene with a dark theme), `day` or `night` |
| `animations` | both | `true` | The animations and the transitions: `false` stops everything that moves in this card, as the reduced motion setting of the system does for all of them |

"Both": the mini card uses the option in its opened view, and its visual editor offers it too.

## How it works

Two datasets of the Rennes Métropole open data portal (Explore API v2.1, no key needed):

- [`ecoles-rennes`](https://data.rennesmetropole.fr/explore/dataset/ecoles-rennes/): every public school and its **supply sector**;
- [`menus-cantines`](https://data.rennesmetropole.fr/explore/dataset/menus-cantines/): one record per **day and sector**, with every course and its label codes.

At each update the integration reads the school's current sector, then the menus of that sector from
two weeks ago on. A school that disappears from `ecoles-rennes` keeps the sector it was added with.

**Toulouse**: the [`menus`](https://data.toulouse-metropole.fr/explore/dataset/menus/) dataset of the Toulouse
Métropole portal, one row per dish, for kindergarten and elementary pupils of the whole city. When there are two
dishes for a course (a choice), both are shown, joined by ` / `; meatless main courses get the vegetarian label.
If the portal can't be reached, its copy on data.gouv.fr is read instead.

**La Rochelle**: the `menus collectifs` file of the La Rochelle agglomeration portal (national format, one row per
dish, published every week about three weeks ahead). Each school kitchen serves its kindergarten and its elementary
pupils; the standard menu is shown, and a main course that is also served in the meatless menu is labelled vegetarian.
If the file moves, its new address is read on the dataset page.

**Any other town**: choose *Another town (national format)* and paste the address of the town's CSV file in the
[`menus collectifs`](https://schema.data.gouv.fr/scdl/menus-collectifs/) format (often found on its open data portal or
on data.gouv.fr). Commas or semicolons, with or without restaurant ids, are both read. For these towns, the
**Menus file address** option reads the menus from a new address without a release.

When the menus of a school cannot be read for a day, a notice shows in **Settings → Repairs** with the source's link;
it goes away once they are read again.

To report a problem, download the diagnostics from **Settings → Devices & services → School Canteen → ⋮ → Download diagnostics** and attach them to the issue.

To debug:

```yaml
logger:
  logs:
    custom_components.school_canteen: debug
```

## Development

```bash
pip install -r requirements_test.txt && pytest
node --test test/*.test.mjs
python scripts/screenshots.py   # README captures (Playwright + ffmpeg)
```

### Releasing

1. Bump the version in `custom_components/school_canteen/manifest.json`, `const.py` and `SCHOOL_CANTEEN_CARD_VERSION` in the card
2. Add a `## <version>` section at the top of [CHANGELOG.md](https://github.com/juju35/ha-school-canteen/blob/main/CHANGELOG.md)
3. Merge to `main`, then run the **Release** workflow by hand (`gh workflow run release.yml`): it creates the tag and the GitHub release with the changelog sections as notes

## Translations

The integration and the card follow the language of Home Assistant. Currently supported:

| Language | Code |
|---|---|
| English | `en` |
| Français | `fr` |
| Deutsch | `de` |
| Español | `es` |
| Српски | `sr` |
| Srpski (latinica) | `sr-Latn` |
| Italiano | `it` |
| Nederlands | `nl` |
| Português | `pt` |
| Português (Brasil) | `pt-BR` |
| Polski | `pl` |
| Română | `ro` |
| Dansk | `da` |
| Svenska | `sv` |
| Български | `bg` |
| Русский | `ru` |
| Українська | `uk` |
| Magyar | `hu` |
| Slovenčina | `sk` |
| Čeština | `cs` |
| Slovenščina | `sl` |
| Latviešu | `lv` |
| Ελληνικά | `el` |

Menus themselves are published in French.

## License

[MIT](https://github.com/juju35/ha-school-canteen/blob/main/LICENSE)

Menu data: open data portals of Rennes Métropole, Toulouse Métropole and the La Rochelle agglomeration. Not affiliated with any of these cities.

## Support

If you find this project useful, you can support its development:

<a href="https://buymeacoffee.com/julienstep9"><img src="https://cdn.buymeacoffee.com/buttons/v2/default-yellow.png" alt="Buy Me a Coffee" height="50"></a>

## School closures

Menus and upcoming lunches honor explicit closure notices and the dedicated all-day HA calendars `calendar.vacances_scolaires` and `calendar.france`. Override the entity IDs with `input_text.school_calendar` and `input_text.holiday_calendar`. A successful calendar response, including an empty one, takes precedence over external data. Dates are refreshed with the menus every six hours.

On French installations, an unavailable calendar falls back to the [ministry school calendar](https://data.education.gouv.fr/explore/dataset/fr-en-calendrier-scolaire/) or [public holidays](https://calendrier.api.gouv.fr/jours-feries/). Only the academy or holiday region and year are requested. Successful responses are cached for 24 hours. Rennes, Toulouse and La Rochelle use Rennes, Toulouse and Poitiers respectively. For other municipalities, set `input_text.school_academy` to an official academy name. Set `input_text.holiday_zone` to override `metropole`. Turn off `input_boolean.school_api` to suppress external calendar requests. Local closures still need an entry or a notice from the menu provider.
