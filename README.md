# Home Assistant BoM Custom Component

[![GitHub Release][releases-shield]][releases]
[![License][license-shield]](LICENSE.md)
[![Home Assistant](https://img.shields.io/badge/Home%20Assistant-2024.11.0+-blue.svg)](https://www.home-assistant.io/)
![Maintenance](https://img.shields.io/maintenance/yes/2026)

⭐ **Finding this useful? [Star the repo](https://github.com/safepay/ha_bom_australia) — it helps others discover it.**

### **This integration only supports locations within Australia.**

A Home Assistant custom component that surfaces [Bureau of Meteorology (BOM)](http://www.bom.gov.au) weather data as a weather entity plus observation, forecast and warning entities.

The BoM API is not meant to be accessed by third parties. For a fully supported API, see my [WillyWeather](https://github.com/safepay/willyweather-forecast-home-assistant) integration, or my [Google Weather](https://github.com/safepay/ha_google_weather) integration.

## Main features

- **Unified weather entity** — current conditions, 7-day daily and hourly forecasts in a single card-ready entity.
- **Per-type warning sensors** — a separate binary sensor for each BOM warning (flood, fire weather, heatwave, severe thunderstorm, and more), each with phase, severity and timing attributes.
- **Detailed rainfall** — totals since 9am and since midnight, plus rolling last-hour and last-10-minute falls.
- **Flexible setup** — find your location by town or postcode, by map coordinate, or from Home Assistant's home location, and pick exactly which entities and sensors to create — all reconfigurable any time without re-adding the integration.

## Installation

This is **not** a default integration; add it as a custom repository.

### Marketplace (recommended)

1. Open the **Marketplace** in Home Assistant, then its three-dot menu, and choose **Custom repositories**.
2. Add `https://github.com/safepay/ha_bom_australia` with category **Integration**.
3. Install **Bureau of Meteorology**, then restart Home Assistant.

### Manual

1. Download the latest [release](https://github.com/safepay/ha_bom_australia/releases).
2. Copy `custom_components/ha_bom_australia` into your Home Assistant `custom_components` directory.
3. Restart Home Assistant.

The directory name (`ha_bom_australia`) and default entity prefix (`bom_`) differ from the original Bureau of Meteorology integration, so both can be installed side by side.

## Configuration

1. Go to **Settings → Devices & Services** and click **+ Add Integration**.
2. Search for **Bureau of Meteorology** (refresh the browser if it doesn't appear).
3. Enter a town name or Australian postcode (e.g. `Melbourne` or `3000`) and search.
4. If more than one place matches, pick yours from the list.
5. Confirm the entity prefix. The nearest forecast location and observation station are shown; some remote locations have forecasts and warnings only, with no observation station.
6. Choose which entity groups to create (weather, observations, forecasts, warnings) and which sensors within each.

Reconfigure any of these later from the integration's **Configure** dialog, including changing the location.

## Entities

### Weather entity

A single entity combining daily and hourly forecasts:

- Current conditions and state from the latest hourly forecast
- Observations: temperature, apparent temperature, dew point, humidity, wind speed/gust/bearing, pressure, visibility
- UV index, wind, and 7-day daily forecast
- Hourly forecast: temperature, dew point, cloud cover, humidity, wind, UV, rain
- Attributes: sunrise/sunset, fire danger, station details, warning count, short forecast text

### Warning binary sensors

One binary sensor per warning type (Flood Watch, Flood Warning, Sheep Graziers, Severe Thunderstorm, Severe Weather, Marine Wind, Hazardous Surf, Heatwave, Frost, Bushwalkers Alert, Fire Weather, Tropical Cyclone, Road Weather). Each is on while a matching warning is active (only cancelled warnings are excluded) and carries the phase, severity, group type and issue/expiry times as attributes.

New warning types added by a later release are off by default on existing installs, because the selection is stored with the config entry. Tick them on from the **Configure** dialog's warning page to enable them.

### Observation and forecast sensors

- Current observations: temperature, humidity, wind, rainfall, and more
- Calculated sensors: dew point (Magnus-Tetens), delta-T, moon phase
- **Moon Phase** — calculated locally, using Home Assistant's moon-integration states (so cards read it directly); illumination % as an attribute
- **Rain Since Midnight**, **Rain Last Hour** and **Rain Last 10 Minutes** — finer-grained rainfall totals now available via the new BOM API (the last two on by default)
- **Hours Until Rain** — hours to the next 3-hour forecast block expecting rain (≥20% chance and some amount); `0` if that block is under way
- **Next Rain Amount** — the upper forecast rain amount (mm) for that block; attributes cover the whole rain event
- Forecast points: min/max temperature, UV index, rain chance, fire danger, wind (peak daytime speed, gust and direction), and more
- Sunrise/sunset times
- **Last Updated** — a diagnostic sensor for when data was last retrieved, with each endpoint's times as attributes (disabled by default; enable it on the integration's entity list)

Today's forecast minimum temperature and fire danger are retained when the API returns `null` for them, which it does late each day.

## Troubleshooting

Enable debug logging for the component:

```yaml
logger:
  default: warn
  logs:
    custom_components.ha_bom_australia: debug
```

Data refreshes no more often than once every 5 minutes. Issues, questions and feature requests are welcome on [GitHub](https://github.com/safepay/ha_bom_australia/issues).

## Credits

A refactor of the original [Bureau of Meteorology integration](https://github.com/bremor/bureau_of_meteorology) by [@bremor](https://github.com/bremor) and [@makin-things](https://github.com/makin-things).

[license-shield]: https://img.shields.io/github/license/safepay/ha_bom_australia.svg
[releases-shield]: https://img.shields.io/github/release/safepay/ha_bom_australia.svg
[releases]: https://github.com/safepay/ha_bom_australia/releases
