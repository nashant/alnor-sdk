"""Unit tests for conversion utility functions."""

import pytest

from alnor_sdk.utils.conversions import (
    celsius_to_raw_temp,
    holding_register_to_modbus_address,
    mode_value_to_speed_range,
    raw_temp_to_celsius,
    speed_to_mode_value,
)


@pytest.mark.unit
class TestHoldingRegisterToModbusAddress:
    """Tests for holding_register_to_modbus_address function."""

    def test_first_register(self):
        """Test conversion of the first holding register (40001)."""
        assert holding_register_to_modbus_address(40001) == 0

    def test_typical_register(self):
        """Test conversion of a typical register address."""
        assert holding_register_to_modbus_address(40100) == 99

    def test_high_register(self):
        """Test conversion of a high register address."""
        assert holding_register_to_modbus_address(49999) == 9998


@pytest.mark.unit
class TestRawTempToCelsius:
    """Tests for raw_temp_to_celsius function."""

    def test_positive_temperature(self):
        """Test conversion of positive temperature."""
        assert raw_temp_to_celsius(235) == 23.5

    def test_zero_temperature(self):
        """Test conversion of zero temperature."""
        assert raw_temp_to_celsius(0) == 0.0

    def test_negative_temperature(self):
        """Test conversion of negative temperature."""
        assert raw_temp_to_celsius(-125) == -12.5

    def test_float_input(self):
        """Test that float input is handled correctly."""
        assert raw_temp_to_celsius(235.0) == 23.5

    def test_fractional_result(self):
        """Test temperature with fractional result."""
        assert raw_temp_to_celsius(183) == 18.3


@pytest.mark.unit
class TestCelsiusToRawTemp:
    """Tests for celsius_to_raw_temp function."""

    def test_positive_temperature(self):
        """Test conversion of positive temperature."""
        assert celsius_to_raw_temp(23.5) == 235

    def test_zero_temperature(self):
        """Test conversion of zero temperature."""
        assert celsius_to_raw_temp(0.0) == 0

    def test_negative_temperature(self):
        """Test conversion of negative temperature."""
        assert celsius_to_raw_temp(-12.5) == -125

    def test_rounding_down(self):
        """Test rounding down to nearest integer."""
        assert celsius_to_raw_temp(23.54) == 235

    def test_rounding_up(self):
        """Test rounding up to nearest integer."""
        assert celsius_to_raw_temp(23.55) == 236

    def test_round_trip_conversion(self):
        """Test that conversion is reversible."""
        original = 23.5
        raw = celsius_to_raw_temp(original)
        result = raw_temp_to_celsius(raw)
        assert result == original


@pytest.mark.unit
class TestSpeedToModeValue:
    """Tests for speed_to_mode_value function."""

    def test_away_mode_minimum(self):
        """Test minimum speed for Away mode."""
        assert speed_to_mode_value(0) == 1

    def test_away_mode_maximum(self):
        """Test maximum speed for Away mode."""
        assert speed_to_mode_value(25) == 1

    def test_home_mode_minimum(self):
        """Test minimum speed for Home mode."""
        assert speed_to_mode_value(26) == 2

    def test_home_mode_maximum(self):
        """Test maximum speed for Home mode."""
        assert speed_to_mode_value(50) == 2

    def test_boost_mode_minimum(self):
        """Test minimum speed for Boost mode."""
        assert speed_to_mode_value(51) == 3

    def test_boost_mode_maximum(self):
        """Test maximum speed for Boost mode."""
        assert speed_to_mode_value(75) == 3

    def test_max_mode_minimum(self):
        """Test minimum speed for Max mode."""
        assert speed_to_mode_value(76) == 4

    def test_max_mode_maximum(self):
        """Test maximum speed for Max mode."""
        assert speed_to_mode_value(100) == 4

    def test_mid_range_speeds(self):
        """Test various mid-range speeds."""
        assert speed_to_mode_value(12) == 1
        assert speed_to_mode_value(38) == 2
        assert speed_to_mode_value(63) == 3
        assert speed_to_mode_value(88) == 4

    def test_negative_speed_raises_error(self):
        """Test that negative speed raises ValueError."""
        with pytest.raises(ValueError, match="Speed must be between 0 and 100"):
            speed_to_mode_value(-1)

    def test_excessive_speed_raises_error(self):
        """Test that speed > 100 raises ValueError."""
        with pytest.raises(ValueError, match="Speed must be between 0 and 100"):
            speed_to_mode_value(101)


@pytest.mark.unit
class TestModeValueToSpeedRange:
    """Tests for mode_value_to_speed_range function."""

    def test_away_mode_range(self):
        """Test speed range for Away mode."""
        assert mode_value_to_speed_range(1) == (0, 25)

    def test_home_mode_range(self):
        """Test speed range for Home mode."""
        assert mode_value_to_speed_range(2) == (26, 50)

    def test_boost_mode_range(self):
        """Test speed range for Boost mode."""
        assert mode_value_to_speed_range(3) == (51, 75)

    def test_max_mode_range(self):
        """Test speed range for Max mode."""
        assert mode_value_to_speed_range(4) == (76, 100)

    def test_invalid_mode_zero(self):
        """Test that mode value 0 raises ValueError."""
        with pytest.raises(ValueError, match="Mode value must be between 1 and 4"):
            mode_value_to_speed_range(0)

    def test_invalid_mode_five(self):
        """Test that mode value 5 raises ValueError."""
        with pytest.raises(ValueError, match="Mode value must be between 1 and 4"):
            mode_value_to_speed_range(5)

    def test_round_trip_consistency(self):
        """Test that speed_to_mode_value and mode_value_to_speed_range are consistent."""
        for speed in [0, 25, 26, 50, 51, 75, 76, 100]:
            mode = speed_to_mode_value(speed)
            min_speed, max_speed = mode_value_to_speed_range(mode)
            assert min_speed <= speed <= max_speed
