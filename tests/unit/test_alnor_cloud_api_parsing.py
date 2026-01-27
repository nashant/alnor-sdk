"""Unit tests for AlnorCloudApi response parsing.

Tests that get_ methods return proper model objects instead of raw dicts.
"""

from unittest.mock import AsyncMock, MagicMock, patch

import pytest

from alnor_sdk.communication.alnor_cloud_api import AlnorCloudApi
from alnor_sdk.models import Bridge, Device, Zone
from alnor_sdk.models.enums import ProductType


class TestAlnorCloudApiParsing:
    """Test Cloud API response parsing to model objects."""

    @pytest.fixture
    def api(self):
        """Create AlnorCloudApi instance."""
        return AlnorCloudApi(username="test@example.com", password="password")

    @pytest.fixture
    def authenticated_api(self, api):
        """Create authenticated AlnorCloudApi instance."""
        api.session_id = "test-session-id"
        return api

    @pytest.mark.asyncio
    async def test_get_bridges_returns_bridge_objects(self, authenticated_api):
        """Test that get_bridges returns Bridge objects."""
        # Mock the API response
        mock_response = {
            "bridges": [
                {"bridgeId": "bridge1", "name": "Main Bridge", "status": "online"},
                {"bridgeId": "bridge2", "name": "Guest Bridge", "status": "offline"},
            ]
        }

        with patch.object(
            authenticated_api, "_make_request", new_callable=AsyncMock
        ) as mock_request:
            mock_request.return_value = mock_response

            bridges = await authenticated_api.get_bridges()

            # Verify return type
            assert isinstance(bridges, list)
            assert len(bridges) == 2
            assert all(isinstance(b, Bridge) for b in bridges)

            # Verify first bridge
            assert bridges[0].bridge_id == "bridge1"
            assert bridges[0].name == "Main Bridge"
            assert bridges[0].status == "online"

            # Verify second bridge
            assert bridges[1].bridge_id == "bridge2"
            assert bridges[1].name == "Guest Bridge"
            assert bridges[1].status == "offline"

    @pytest.mark.asyncio
    async def test_get_devices_returns_device_objects(self, authenticated_api):
        """Test that get_devices returns Device objects."""
        # Mock the API response with HRU product ID
        mock_response = {
            "devices": [
                {
                    "deviceId": "device1",
                    "name": "Living Room HRU",
                    "productId": "0001c89f",  # HRU product ID
                    "zoneName": "Zone 1",
                },
                {
                    "deviceId": "device2",
                    "name": "Bedroom Sensor",
                    "productId": "0001c845",  # CO2 sensor
                    "zoneName": None,
                },
            ]
        }

        with patch.object(
            authenticated_api, "_make_request", new_callable=AsyncMock
        ) as mock_request:
            mock_request.return_value = mock_response

            devices = await authenticated_api.get_devices("bridge1")

            # Verify return type
            assert isinstance(devices, list)
            assert len(devices) == 2
            assert all(isinstance(d, Device) for d in devices)

            # Verify first device
            assert devices[0].device_id == "device1"
            assert devices[0].name == "Living Room HRU"
            assert devices[0].product_id == "0001c89f"
            assert devices[0].product_type == ProductType.HEAT_RECOVERY_UNIT
            assert devices[0].host == ""  # Cloud devices have empty host
            assert devices[0].zone_name == "Zone 1"

            # Verify second device
            assert devices[1].device_id == "device2"
            assert devices[1].name == "Bedroom Sensor"
            assert devices[1].product_id == "0001c845"
            assert devices[1].product_type == ProductType.CO2_SENSOR_VMS
            assert devices[1].host == ""
            assert devices[1].zone_name is None

    @pytest.mark.asyncio
    async def test_get_devices_skips_unknown_products(self, authenticated_api):
        """Test that get_devices skips devices with unknown product types."""
        # Mock the API response with unknown product ID
        mock_response = {
            "devices": [
                {
                    "deviceId": "device1",
                    "name": "Known Device",
                    "productId": "0001c89f",  # Known HRU
                },
                {
                    "deviceId": "device2",
                    "name": "Unknown Device",
                    "productId": "0000ffff",  # Unknown product
                },
            ]
        }

        with patch.object(
            authenticated_api, "_make_request", new_callable=AsyncMock
        ) as mock_request:
            mock_request.return_value = mock_response

            devices = await authenticated_api.get_devices("bridge1")

            # Only known device should be returned
            assert len(devices) == 1
            assert devices[0].device_id == "device1"

    @pytest.mark.asyncio
    async def test_list_zones_returns_zone_objects(self, authenticated_api):
        """Test that list_zones returns Zone objects."""
        # Mock the API response
        mock_response = {
            "zones": [
                {"zoneId": "zone1", "name": "Living Room"},
                {"zoneId": "zone2", "name": "Bedroom"},
            ]
        }

        with patch.object(
            authenticated_api, "_make_request", new_callable=AsyncMock
        ) as mock_request:
            mock_request.return_value = mock_response

            zones = await authenticated_api.list_zones("bridge1")

            # Verify return type
            assert isinstance(zones, list)
            assert len(zones) == 2
            assert all(isinstance(z, Zone) for z in zones)

            # Verify first zone
            assert zones[0].zone_id == "zone1"
            assert zones[0].name == "Living Room"
            assert zones[0].device_ids == []  # API doesn't return device_ids

            # Verify second zone
            assert zones[1].zone_id == "zone2"
            assert zones[1].name == "Bedroom"
            assert zones[1].device_ids == []

    @pytest.mark.asyncio
    async def test_create_zone_returns_zone_object(self, authenticated_api):
        """Test that create_zone returns a Zone object."""
        # Mock the API response
        mock_response = {"zoneId": "zone123"}

        with patch.object(
            authenticated_api, "_make_request", new_callable=AsyncMock
        ) as mock_request:
            mock_request.return_value = mock_response

            zone = await authenticated_api.create_zone("bridge1", "New Zone")

            # Verify return type
            assert isinstance(zone, Zone)
            assert zone.zone_id == "zone123"
            assert zone.name == "New Zone"
            assert zone.device_ids == []

    @pytest.mark.asyncio
    async def test_update_zone_returns_zone_object(self, authenticated_api):
        """Test that update_zone returns a Zone object."""
        with patch.object(
            authenticated_api, "_make_request", new_callable=AsyncMock
        ) as mock_request:
            mock_request.return_value = {}

            zone = await authenticated_api.update_zone("bridge1", "zone1", "Updated Zone")

            # Verify return type
            assert isinstance(zone, Zone)
            assert zone.zone_id == "zone1"
            assert zone.name == "Updated Zone"
            assert zone.device_ids == []

    @pytest.mark.asyncio
    async def test_update_bridge_name_returns_bridge_object(self, authenticated_api):
        """Test that update_bridge_name returns a Bridge object."""
        with patch.object(
            authenticated_api, "_make_request", new_callable=AsyncMock
        ) as mock_request:
            mock_request.return_value = {}

            bridge = await authenticated_api.update_bridge_name("bridge1", "New Name")

            # Verify return type
            assert isinstance(bridge, Bridge)
            assert bridge.bridge_id == "bridge1"
            assert bridge.name == "New Name"

    @pytest.mark.asyncio
    async def test_delete_zone_returns_none(self, authenticated_api):
        """Test that delete_zone returns None."""
        with patch.object(
            authenticated_api, "_make_request", new_callable=AsyncMock
        ) as mock_request:
            mock_request.return_value = {}

            result = await authenticated_api.delete_zone("bridge1", "zone1")

            # Verify return type
            assert result is None

    @pytest.mark.asyncio
    async def test_set_device_zone_returns_none(self, authenticated_api):
        """Test that set_device_zone returns None."""
        with patch.object(
            authenticated_api, "_make_request", new_callable=AsyncMock
        ) as mock_request:
            mock_request.return_value = {}

            result = await authenticated_api.set_device_zone("device1", "zone1")

            # Verify return type
            assert result is None

    @pytest.mark.asyncio
    async def test_update_device_name_returns_none(self, authenticated_api):
        """Test that update_device_name returns None."""
        with patch.object(
            authenticated_api, "_make_request", new_callable=AsyncMock
        ) as mock_request:
            mock_request.return_value = {}

            result = await authenticated_api.update_device_name("device1", "New Name")

            # Verify return type
            assert result is None
