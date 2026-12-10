"""Regression tests for the location used when setting up the collector."""

from types import SimpleNamespace
from unittest import IsolatedAsyncioTestCase
from unittest.mock import AsyncMock, Mock, patch

from custom_components import ha_bom_australia as bom


class CollectorLocationTests(IsolatedAsyncioTestCase):
    async def asyncSetUp(self):
        self.hass = SimpleNamespace(
            data={},
            config_entries=SimpleNamespace(
                async_forward_entry_setups=AsyncMock(),
                async_update_entry=Mock(),
            ),
        )
        self.entry = SimpleNamespace(
            entry_id="test-entry",
            title="Mount Martha",
            data={
                bom.CONF_WEATHER_NAME: "Mount Martha",
                bom.CONF_LATITUDE: -38.26,
                bom.CONF_LONGITUDE: 145.02,
                bom.CONF_PLACE_ID: "mount-martha",
                bom.CONF_GRID_X: 554,
                bom.CONF_GRID_Y: 134,
                bom.CONF_STATION: "86371",
                bom.CONF_AACS: ["original-area"],
                bom.CONF_TIMEZONE: "Australia/Melbourne",
            },
            options={},
            add_update_listener=Mock(),
        )

    async def setup_collector(self):
        with (
            patch.object(bom, "async_get_clientsession"),
            patch.object(bom, "BomDataUpdateCoordinator") as coordinator,
            patch.object(bom.ir, "async_delete_issue"),
            patch.object(bom.ir, "async_create_issue") as self.create_issue,
            patch.object(
                bom, "resolve_coordinate", return_value=None
            ) as self.resolve_coordinate,
        ):
            coordinator.return_value.async_load_temps = AsyncMock()
            coordinator.return_value.async_config_entry_first_refresh = AsyncMock()
            self.assertTrue(await bom.async_setup_entry(self.hass, self.entry))
        return self.hass.data[bom.DOMAIN][self.entry.entry_id][bom.COLLECTOR]

    async def test_setup_uses_location_saved_in_options(self):
        original = await self.setup_collector()
        self.assertEqual(original.station, "86371")
        self.assertEqual((original.grid_x, original.grid_y), (554, 134))

        self.entry.options = {
            bom.CONF_WEATHER_NAME: "HMAS Cerberus",
            bom.CONF_LATITUDE: -38.37,
            bom.CONF_LONGITUDE: 145.18,
            bom.CONF_PLACE_ID: "hmas-cerberus",
            bom.CONF_GRID_X: 557,
            bom.CONF_GRID_Y: 132,
            bom.CONF_STATION: "86361",
            bom.CONF_AACS: ["new-area"],
            bom.CONF_TIMEZONE: "Australia/Melbourne",
        }

        collector = await self.setup_collector()

        self.assertEqual(collector.name, "HMAS Cerberus")
        self.assertEqual(collector.location_key, "hmas-cerberus")
        self.assertEqual((collector.latitude, collector.longitude), (-38.37, 145.18))
        self.assertEqual((collector.grid_x, collector.grid_y), (557, 132))
        self.assertEqual(collector.station, "86361")
        self.assertEqual(collector.aacs, ["new-area"])
        self.assertEqual(self.entry.data[bom.CONF_PLACE_ID], "mount-martha")

    async def test_resolved_options_skip_legacy_lookup(self):
        del self.entry.data[bom.CONF_PLACE_ID]
        self.entry.options = {
            bom.CONF_PLACE_ID: "forecast-only",
            bom.CONF_WEATHER_NAME: "Forecast Only",
            bom.CONF_LATITUDE: -38.42,
            bom.CONF_LONGITUDE: 145.15,
            bom.CONF_GRID_X: 556,
            bom.CONF_GRID_Y: 130,
            bom.CONF_STATION: None,
            bom.CONF_AACS: [],
        }

        collector = await self.setup_collector()

        self.resolve_coordinate.assert_not_awaited()
        self.create_issue.assert_not_called()
        self.assertEqual(collector.location_key, "forecast-only")
        self.assertIsNone(collector.station)
        self.assertEqual(collector.aacs, [])

    async def test_legacy_location_still_uses_resolved_entry_data(self):
        self.entry.options = {
            bom.CONF_LATITUDE: -38.37,
            bom.CONF_LONGITUDE: 145.18,
        }

        collector = await self.setup_collector()

        self.assertEqual(collector.location_key, "mount-martha")
        self.assertEqual((collector.latitude, collector.longitude), (-38.26, 145.02))
        self.assertEqual((collector.grid_x, collector.grid_y), (554, 134))
        self.assertEqual(collector.station, "86371")
