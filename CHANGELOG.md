# Changelog

## 1.0.0 - 2026-12-12

### Features
- First release: canteen menus of the public kindergartens and elementary schools of Rennes, from the Rennes Métropole open data portal (`ecoles-rennes` + `menus-cantines`).
- Config flow to pick the school to follow (one entry per school, schools already followed left out).
- Sensors **Today's lunch** and **Next lunch** (main course as state, every course, labels and comments as attributes, the next 10 lunches on Next lunch), refreshed at midnight.
- Calendar **Canteen menu**: one all-day event per lunch.
- Option to pick the kindergarten or the elementary afternoon snack.
- **School Canteen card** and **mini card**, served by the integration and added to the dashboard resources: today's and tomorrow's lunch side by side, the week strip and the week grid, an illustrated header with a night scene, a visual editor; the **Today's lunch** sensor gains a `week` attribute (Monday to Friday) for it.
- Diagnostics, and translations in 23 languages.
