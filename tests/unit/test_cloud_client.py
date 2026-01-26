"""Unit tests for CloudClient temperature normalization.

Tests the fix for temperature values being displayed as 1/10th their actual value.
Cloud API returns Celsius directly, but Modbus returns raw values (Celsius * 10).
CloudClient normalizes Cloud API values to match Modbus format.
"""

import pytest
from unittest.mock import AsyncMock, MagicMock

from alnor_sdk.communication.cloud_client import CloudClient


class TestCloudClientTemperatureNormalization:
    """Test temperature value normalization in CloudClient."""

    @pytest.fixture
    def mock_api(self):
        """Create mock AlnorCloudApi."""
        api = MagicMock()
        api.read_registers = AsyncMock()
        return api

    @pytest.fixture
    def cloud_client(self, mock_api):
        """Create CloudClient with mock API."""
        return CloudClient(mock_api, "test-device-id")

    @pytest.mark.asyncio
    async def test_read_register_temperature_normalization(self, cloud_client, mock_api):
        """Test that temperature registers are normalized (multiplied by 10)."""
        # Cloud API returns 21.5°C
        mock_api.read_registers.return_value = {"41005": 21.5}

        # Read indoor temperature register
        result = await cloud_client.read_register(41005)

        # Should be normalized to raw format: 21.5 * 10 = 215
        assert result == 215

    @pytest.mark.asyncio
    async def test_read_register_non_temperature_passthrough(self, cloud_client, mock_api):
        """Test that non-temperature registers are not normalized."""
        # Cloud API returns speed value
        mock_api.read_registers.return_value = {"41001": 75}

        # Read fan speed register (not a temperature)
        result = await cloud_client.read_register(41001)

        # Should pass through unchanged
        assert result == 75

    @pytest.mark.asyncio
    async def test_read_registers_batch_temperature_normalization(self, cloud_client, mock_api):
        """Test batch read with temperature normalization."""
        # Cloud API returns mixed values
        mock_api.read_registers.return_value = {
            "41005": 21.5,  # Indoor temp (should be normalized)
            "41007": 12.3,  # Outdoor temp (should be normalized)
            "41001": 78,    # Fan speed (should not be normalized)
        }

        # Read multiple registers
        result = await cloud_client.read_registers_batch([41005, 41007, 41001])

        # Temperatures should be normalized, fan speed unchanged
        assert result[41005] == 215  # 21.5 * 10
        assert result[41007] == 123  # 12.3 * 10
        assert result[41001] == 78   # unchanged

    @pytest.mark.asyncio
    async def test_all_temperature_registers_normalized(self, cloud_client, mock_api):
        """Test that all known temperature registers are normalized."""
        temperature_registers = {
            41000: 22.5,  # AMBIENT_TEMPERATURE (humidity sensor)
            41005: 21.5,  # INDOOR_TEMPERATURE (HRU)
            41007: 12.3,  # OUTDOOR_TEMPERATURE (HRU)
            41009: 18.7,  # EXHAUST_TEMPERATURE (HRU)
            41011: 20.1,  # SUPPLY_TEMPERATURE (HRU)
        }

        for address, temp_celsius in temperature_registers.items():
            mock_api.read_registers.return_value = {str(address): temp_celsius}
            result = await cloud_client.read_register(address)
            expected = round(temp_celsius * 10)
            assert result == expected, f"Register {address}: expected {expected}, got {result}"

    @pytest.mark.asyncio
    async def test_temperature_rounding(self, cloud_client, mock_api):
        """Test that temperature values are rounded correctly."""
        # Test rounding with fractional values
        test_cases = [
            (21.54, 215),  # Rounds down
            (21.55, 216),  # Rounds up
            (21.56, 216),  # Rounds up
            (21.44, 214),  # Rounds down
            (21.45, 214),  # Rounds down (Python uses banker's rounding)
        ]

        for temp_input, expected in test_cases:
            mock_api.read_registers.return_value = {"41005": temp_input}
            result = await cloud_client.read_register(41005)
            assert result == expected, f"Input {temp_input}: expected {expected}, got {result}"

    @pytest.mark.asyncio
    async def test_integer_temperature_values(self, cloud_client, mock_api):
        """Test that integer temperature values are handled correctly."""
        # Cloud API might return integers instead of floats
        mock_api.read_registers.return_value = {"41005": 21}

        result = await cloud_client.read_register(41005)

        # Should be normalized: 21 * 10 = 210
        assert result == 210

    @pytest.mark.asyncio
    async def test_negative_temperature_normalization(self, cloud_client, mock_api):
        """Test normalization of negative temperatures."""
        # Cloud API returns negative temperature
        mock_api.read_registers.return_value = {"41007": -5.5}

        result = await cloud_client.read_register(41007)

        # Should be normalized: -5.5 * 10 = -55
        assert result == -55

    @pytest.mark.asyncio
    async def test_zero_temperature_normalization(self, cloud_client, mock_api):
        """Test normalization of zero temperature."""
        mock_api.read_registers.return_value = {"41005": 0.0}

        result = await cloud_client.read_register(41005)

        # Should be normalized: 0.0 * 10 = 0
        assert result == 0
