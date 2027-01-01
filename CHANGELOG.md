# Changelog

## 1.5.0 - 2027-01-01

### Features
- **`animations: false`**: stops everything that moves in one card, its animations and its transitions, and keeps its states and its buttons. In YAML and in the visual editor, for the full card and the mini card. Nothing changes without it, and the reduced motion setting of the system still stops them everywhere.

### Performance
- The JavaScript files of the release are minified: they are about a quarter smaller, so dashboards download and read them faster. Nothing else changes.
- The card shows faster the first time after an update, away from home above all: Home Assistant now sends the files of the integration compressed, 20 KB instead of 60 KB

## 1.4.2 - 2026-12-27

### Fixes
- When a value changes, the card is updated in place instead of being written again: hover, focus, scroll and animations are kept.

## 1.4.1 - 2026-12-26

### Fixes
- The dashboard no longer jumps back up when the card is drawn again.

## 1.4.0 - 2026-12-22

### Features
- The card's header is redrawn as the self-service counter, day and night: the menu board, the dishes behind the glass and the pot steaming on days with a lunch; the shutter down without one.
- The picture fades in right of the text, whatever the length of the title and the width of the card.

## 1.3.3 - 2026-12-21

### Fixes
- The day classes resume after a school break has its lunch again when the closures come from the ministry's calendar (it was counted as the last day of the break).
- The menus are read again once Home Assistant has started, so that the school and public holiday calendars are taken into account right after a restart.

## 1.3.2 - 2026-12-21

### Fixes
- Card and mini card: the next lunch is no longer titled "Tomorrow" when it is on a later day (holidays, eve of a public holiday, Friday). It shows its own day, with the date when it is a week away or more.

## 1.3.1 - 2026-12-21

### Fixes
- Honor explicit Rennes school closure notices even when the daily record includes dishes.

## 1.3.0 - 2026-12-13

### Features
- New icon, in the shared style of the ha-* integrations: a rounded tile in the colour of its family, a white pictogram that says what it does and a round badge for the detail (mdi:silverware-fork-knife + mdi:school).

## 1.2.0 - 2026-12-12

### Features
- **La Rochelle**: follow a school kitchen of the city, for its kindergarten or its elementary pupils (La Rochelle agglomeration open data, national `menus collectifs` format). The standard menu is shown; a main course that is also the meatless menu gets the `vegetarian` label, and organic, Label Rouge, AOP and Bleu-Blanc-Cœur dishes get their labels. If the file moves, its new address is found on the dataset page.
- **Any other town** publishing the national `menus collectifs` format: give the address of its CSV file, then pick the school kitchen.
- Option **Menus file address** (`menus collectifs` towns): read the menus from another address without waiting for a release.
- A **repair issue** shows in Settings → Repairs when the menus of a school could not be read for a day; it goes away once they are read again.
- The "cannot connect" message no longer names Rennes Métropole.

## 1.1.0 - 2026-12-12

### Features
- **Toulouse**: the configuration starts with the city; for Toulouse, pick the kindergarten or the elementary menu, which the city publishes for all its schools (Toulouse Métropole open data, `menus` dataset, with the data.gouv.fr copy as a fallback). Meatless main courses get the `vegetarian` label.

## 1.0.1 - 2026-12-12

### Fixes
- A day whose courses all say "FERIE" (or "VACANCES", "FERME"…) is a day without lunch, with that reason, instead of a lunch made of "FERIE".
- Label codes: a code field holding a sentence ("Repas de fin d'année") or a closing word no longer gives labels such as `repas` or `de`; a text repeated in every course is shown once, as the main course.
- Card: on Saturday and Sunday the two columns show the next two lunches (Monday and Tuesday), and the week strip is titled "Next week".
- Today's lunch sensor: `date` is today's date on a day without menu (it was empty).

## 1.0.0 - 2026-12-12

### Features
- First release: canteen menus of the public kindergartens and elementary schools of Rennes, from the Rennes Métropole open data portal (`ecoles-rennes` + `menus-cantines`).
- Config flow to pick the school to follow (one entry per school, schools already followed left out).
- Sensors **Today's lunch** and **Next lunch** (main course as state, every course, labels and comments as attributes, the next 10 lunches on Next lunch), refreshed at midnight.
- Calendar **Canteen menu**: one all-day event per lunch.
- Option to pick the kindergarten or the elementary afternoon snack.
- **School Canteen card** and **mini card**, served by the integration and added to the dashboard resources: today's and tomorrow's lunch side by side, the week strip and the week grid, an illustrated header with a night scene, a visual editor; the **Today's lunch** sensor gains a `week` attribute (Monday to Friday) for it.
- Diagnostics, and translations in 23 languages.
