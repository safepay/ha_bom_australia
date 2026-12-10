# Bureau of Meteorology (`ha_bom_australia`)

A Home Assistant custom integration, distributed via HACS, that surfaces
Australian Bureau of Meteorology weather data as a weather entity plus
observation, forecast and warning entities.

## Git conventions

**Never add a Claude signature to commits or pull requests.** Specifically, do
not append `Co-Authored-By: Claude ...`, `🤖 Generated with [Claude Code]`, or
any equivalent attribution trailer or footer. Commit messages and PR bodies
should read as if written by the maintainer.

- Never commit directly to `main`. Branch first, then merge via pull request.
- Branch names: `<type>/<kebab-case-summary>`, e.g. `fix/weather-daily-partial-day`.
- Commit subjects and pull request titles use conventional prefixes: `fix:`,
  `feat:`, `chore:`.
- Write a body when the *why* isn't obvious from the subject; skip it for trivia.

## Layout

```
custom_components/ha_bom_australia/
├── __init__.py       # setup/unload, BomDataUpdateCoordinator, config entry migration
├── config_flow.py    # ConfigFlow + BomOptionsFlow (name/postcode search, entity selection)
├── const.py          # DOMAIN, CONF_* keys, condition/icon maps, SensorEntityDescriptions
├── weather.py        # WeatherBase -> BomWeather
├── sensor.py         # SensorBase -> Observation/Forecast/Warnings sensors
├── binary_sensor.py  # BomWarningSensor
└── PyBoM/            # self-contained BOM API client (no external SDK)
    ├── collector.py  # Collector + search_locations/resolve_place; fetches the website API
    ├── const.py      # URLs, USER_AGENT, icon_descriptor(), uv_category(), maps
    └── helpers.py    # pure transforms (build_observations/daily/hourly/warnings), rain_chunks
```

`api doc/NEW_API.md` documents the current `api.bom.gov.au` website API this
integration targets (the old `api.weather.bom.gov.au/v1` geohash API was retired
in December 2026 and now returns 403). There is no test suite; the pure
transforms in `PyBoM/helpers.py` are kept free of HA/aiohttp so they can be
validated against captured JSON responses.

## How it works

- **Config flow only** — no YAML. `CONFIG_SCHEMA` is `config_entry_only_config_schema`.
  Config entries are at version 3; `async_migrate_entry` upgrades v1's
  `forecasts_basename` to `weather_name` (→v2) and bumps v2→v3. A migrated entry
  has no `place_id`; `async_setup_entry` calls `_ensure_resolved` to resolve one
  from the saved coordinate (`resolve_coordinate`), or raises a reconfigure
  Repair and retries on the next reload.
- **Four identifiers replace the geohash.** A location resolves — by name via
  `resolve_place`, or by coordinate via `resolve_coordinate` (NEW_API.md §3.3) —
  to a `place_id`, a forecast grid cell (`grid_x`/`grid_y`), a `bom_stn_num`
  station and a set of `aac` area codes, all cached on the config entry.
  Observations need the station; forecast text and fire danger need the aacs;
  forecasts need the grid cell; warnings use the coordinate. The config flow
  offers three ways in: use Home Assistant's home coordinate, search by
  name/postcode, or enter a latitude/longitude. There is no affine grid-cell
  fallback: an unresolved entry skips forecasts until the coordinate resolves.
- `BomDataUpdateCoordinator` polls every 5 minutes with a 60-second debouncer.
  One `Collector.async_update()` fetches observations, `forecasts/daily`,
  `forecasts/texts`, `forecasts/astro`, `forecasts/1hourly`, `forecasts/3hourly`
  and `warnings/list`, then reshapes them (via the `build_*` transforms) into the
  same internal `{"metadata": ..., "data": ...}` envelopes the entities read, so
  the platforms were left almost untouched. Hourly = `1hourly` joined with
  `3hourly` (temp/wind in one, rain/icon in the other); daily = the grid daily
  merged with `texts` and `astro` by date.
- `Collector._fetch` retries 3 times with exponential backoff, rejects a
  CDN-stale response (older `meta.issue_time_utc` than one already seen) and
  falls back to a per-endpoint in-memory cache (≤24h), so a BOM outage degrades
  rather than blanking entities.
- Entity ids come from each entity's name, e.g.
  `sensor.bom_<name>_<forecast>_<day>` (day last; weather cards rely on it).
  Unique ids come from `entity_prefix`, via the helpers in `const.py`. Never
  change either: it orphans users' entities.
- `async_unload_entry` prunes registry entries by unique id. A new entity must
  be added to `_configured_unique_ids` or it is pruned on every reload.

## Gotchas that have caused bugs before

- **BOM returns `null` constantly.** `temp_min`, `temp_max`, `fire_danger` and
  `fire_danger_category` for today are persisted to a HA `Store` and restored
  when the API omits them. Day 0's `temp_min_cel` is normally absent (the
  overnight min has passed) — this is why the persistence exists. Guard every
  field read; assume nothing is present.
- **The website API is bot-managed.** `api.bom.gov.au` sits behind Akamai; the
  default curl/python User-Agent gets a 404 HTML block page, and a User-Agent
  containing a URL (`+https://...`) is *also* blocked. `USER_AGENT` in
  `PyBoM/const.py` is a plain token for this reason. `warnings/list` rejects a
  coordinate with more than 2 decimal places.
- **`sunny` vs `clear`** — BOM reports the same clear sky as `sunny` by day and
  `clear` by night. The website API gives a numeric `icon_code`;
  `icon_descriptor()` maps it to a descriptor and `apply_day_night()` (both in
  `PyBoM/const.py`) reconciles the day/night form. For the hourly forecast the
  day/night state is derived from the astro sun times.
- **Fire danger and worded text moved to `forecasts/texts`** (keyed by `aac`),
  separate from the grid daily forecast; UV category is no longer a field and is
  bucketed locally by `uv_category()`. The daily forecast is built by merging
  `daily`, `texts` (one fewer day) and `astro` **by date**, never by index.
- Icon descriptors map through `MAP_MDI_ICON` (Material icons) *and*
  `MAP_CONDITION` (HA weather states). A new BOM `icon_code` needs an entry in
  `MAP_ICON_CODE` plus matching descriptors in both those maps.

## Versioning and releases

The version lives in exactly one place: `version` in `manifest.json`. Don't edit
it by hand and don't create tags manually — run the **Release** workflow
(`.github/workflows/release.yml`), which bumps the manifest, tags the commit and
creates the GitHub release that HACS reads. See `.github/RELEASING.md`.

Note that HACS shows release notes in Home Assistant's update dialog,
cumulatively across every release between the user's installed version and the
latest, so notes need to read well standalone.

## Validation

Hassfest and HACS validation run on every push and pull request
(`.github/workflows/hassfest.yml`, `validate.yml`). Both must be green before a
release is cut. Keep `manifest.json` keys in the order hassfest expects.
