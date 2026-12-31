# Repository guide for agents

## Commits
- Write every commit message in **English**, following **Conventional Commits**:
  `type(scope): subject` — types: `feat`, `fix`, `chore`, `docs`, `style`, `refactor`,
  `perf`, `test`, `build`, `ci`, `revert`. Subject in imperative mood, lower case,
  no trailing period, ≤ 72 chars.
- Author identity must be **juju35** (`juju35 <julienstephan29@gmail.com>`), never an assistant identity.
- Messages are checked by **commitlint** (Conventional Commits) via the pre-commit
  `commit-msg` hook; run `pre-commit install` once so the hook is active locally.
- **External contributions**: add the contributor as a commit **co-author** (their GitHub
  noreply address) **only** when they supplied a patch/PR or a translation — never for a
  mere idea or feature issue.
- Keep history clean and linear: small, focused commits, one logical change each.
- `main` is protected by a ruleset: **squash-merge only**, the commit message is the PR
  **title + description** (not the commit list, so the screenshots bot's `[skip ci]` never
  reaches `main`); tags follow a `v*` ruleset.

## Before opening a PR — run the checks locally
CI mirrors these; running them first avoids round-trips:
```sh
pre-commit run -a
vulture custom_components .vulture_whitelist.py --min-confidence 60
npx --yes jscpd@5.4.2 .
pytest
node --test test/*.test.mjs
```

## Releasing — how it works here
**No merge publishes a release**, a `feat` or a `fix` included: a release is started by hand only, with the Release
workflow (`gh workflow run release.yml`), when the maintainer asks for it. It publishes the version of `main` if it
has no tag yet. The notes
gather the CHANGELOG sections of every version since the previous tag.
`release-notes.sh` opens them with a call for support (Buy Me a Coffee, a star): never write these in the CHANGELOG.
**Never create a tag by hand.**

The `Version consistency` check (validate.yml) requires the **same version in every place**,
or the release fails.

The release adds a `.gz` next to each JavaScript file: Home Assistant serves it in the file's place. Replacing a file of an
installed release by hand means removing its `.gz` too.

- The release minifies the frontend with `scripts/minify.mjs` (esbuild) before the zip; sources, tests and screenshots keep the readable files.

## Bumping the version
This is an **INTEGRATION** repo. A bump is complete only when **every** file below
carries the new version, updated together in one commit:
1. `CHANGELOG.md` → add a "## X.Y.Z - YYYY-MM-DD" section at the top (`### Features` | `Fixes` | `Performance` | `Maintenance`).
2. `custom_components/school_canteen/manifest.json` → `"version": "X.Y.Z"`.
3. `custom_components/school_canteen/const.py` → `VERSION: Final = "X.Y.Z"`.
4. `custom_components/school_canteen/frontend/school-canteen-card.js` → `SCHOOL_CANTEEN_CARD_VERSION = 'X.Y.Z'`
   (checked by Version consistency and by the card tests).
- Bump rule: `fix` → patch, `feat` → minor, breaking change → major.
- **Bump only when what users install changes** (shipped code, translations, assets of the
  release). CI, workflows, tests, screenshots, README, lint config, CLAUDE.md: no bump, no
  CHANGELOG entry, no version in the title (e.g. `ci: …`, `docs: …`, `test: …`, `chore: …`).
- A change that waits for the next version goes under `## Unreleased` at the top of the changelog, without a
  bump; the next bump turns that heading into its own `## X.Y.Z - YYYY-MM-DD` section.
- A bumping PR/commit title carries the version in parentheses, e.g. `feat: new option (X.Y.Z)`.

## README layout
- Header order: H1, then the badge row, then the repo's **own logo** centered under the badges —
  `<p align="center"><img src=".../custom_components/school_canteen/brand/icon.png" width="120"></p>`.
- Keep image `width`/`height` bounded so it doesn't render oversized (HACS/Marketplace).
- The README is consumed by the **homeassistant-projects** showcase site at build — keep its
  structure intact. Keep the **Marketplace** install section (badge/button, "Settings →
  Marketplace → Add from link", `/local/community/` resources) and the **Buy Me a Coffee**
  link; the public description must not mention the author's city.

## Data source
Standalone integration (no `## Supported integrations` section): it reads the Rennes Métropole open
data portal (Explore API v2.1), datasets `ecoles-rennes` (school → supply sector) and `menus-cantines`
(one record per day and sector). `gouter` is the kindergarten snack, `gouter_02` the elementary one.
Toulouse (`toulouse.py`): Toulouse Métropole portal dataset `menus` (lower-case fields, one row per dish,
`ordre_plat` = course, `libelle_population_cible` `.Maternelle`/`.Primaire`, `PSV*` codes = meatless), one
city-wide menu per population; fallback on its data.gouv.fr copy (tabular API, capitalised columns).
La Rochelle and any other town (`scdl.py`): one CSV in the national `menus collectifs` format (SCDL), read whole
(`,` or `;`); school kitchens = restaurant type maternelle/élémentaire or `… SCOLAIRE`, kitchen key `menuRestaurantId`
else `menuRestaurantNom`, `menuRestaurantConvive` maternelle/élémentaire, empty diet (`[]`) = standard menu. La Rochelle's
file is found again on its dataset page (`ctx-dataset-schema` → `resources_versions`) when gone; other towns use the
address given in the flow or the `csv_url` option. A source down for 24 h raises the `source_unreachable` repair issue.
Tests use recorded-shape fixtures (`tests/conftest.py`): no network in tests.

## Translations
- English is the source. Keep every language in sync when a user-facing string changes.
- Languages to keep in sync: en, fr, de, es, it, nl, pt, pl, sr, sr-Latn, ro, da, sv, bg, ru, uk, hu, sk, cs, sl, lv, el (no Irish or Maltese).
- Integration strings: `custom_components/school_canteen/translations/*.json` (all languages).
- Card strings: the `STRINGS` table at the top of the card file (all languages, checked by the card tests).

## Card — UX & rendering
- The card ships in `custom_components/school_canteen/frontend/` (one classic script, no build) and is registered as a
  dashboard resource by the integration (`frontend.py`).
- Check rendering under **WebKit/Safari**. New card or visual rework: **propose design options to choose from** first.
- The mini-card's visual editor also exposes the full-card options its opened view uses (README "both"); complex
  options stay YAML-only.

## Screenshots
Rendered by `scripts/screenshots.py` (Playwright + ffmpeg, frozen animations, mock data) and committed on the PR branch
by the Screenshots workflow as the `juju35-screenshots[bot]` App — **do not edit or commit them by hand**. English,
light/dark twins, neutral data, one GIF per distinct animation. Comparison is exact.
No capture that serves no purpose: every file in `screenshots/` is shown in the README, and the README shows only captures the scripts render — `scripts/check_screenshots.py` (pre-commit hook `screenshots-used`, run in CI) fails otherwise. A capture no longer shown is removed from the screenshot list and deleted; a new one is added to the README with its twin. Tests on `screenshots/` flag only orphan files, never a capture just listed and not rendered yet (the workflow commits it after the first push).

## Conventions
- Prefer YAML over UI configuration; keep configurations minimal; test iteratively.
- Keep `ha-*` repos **independent**: no shared/factored code across repos — duplication is fine.
- English-only README; mock/neutral data in any published screenshot.
- Call it the **Marketplace** (Home Assistant 2026.11), not HACS, in docs, issue comments
  and user replies.
- Reply to GitHub issues in the **language of the issue / reporter**, not French by default.
