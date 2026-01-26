"""Tests for CLI configuration management."""

import json
import tempfile
from pathlib import Path

import pytest

from alnor_sdk.cli.config import Config


@pytest.fixture
def temp_config_file():
    """Create a temporary config file."""
    with tempfile.NamedTemporaryFile(mode="w", suffix=".json", delete=False) as f:
        config_path = Path(f.name)
        yield config_path
    config_path.unlink(missing_ok=True)


def test_config_default_path():
    """Test default config path generation."""
    config = Config()
    assert config.path.name == "config.json"
    assert "alnor" in str(config.path)


def test_config_custom_path(temp_config_file):
    """Test config with custom path."""
    config = Config(temp_config_file)
    assert config.path == temp_config_file


def test_config_default_values(temp_config_file):
    """Test default configuration values."""
    config = Config(temp_config_file)

    assert config.get("connection.type") == "cloud"
    assert config.get("connection.timeout") == 10.0
    assert config.get("output.format") == "auto"
    assert config.get("output.color") is True
    assert config.get("output.watch_interval") == 5
    assert config.get("devices") == {}
    assert config.get("zones") == {}


def test_config_get_nested(temp_config_file):
    """Test getting nested config values."""
    config = Config(temp_config_file)

    assert config.get("connection.type") == "cloud"
    assert config.get("cloud.api_url") == "https://api.connect2myhome.eu/v1"
    assert config.get("modbus.port") == 502


def test_config_get_with_default(temp_config_file):
    """Test getting config with default value."""
    config = Config(temp_config_file)

    assert config.get("nonexistent", "default") == "default"
    assert config.get("connection.nonexistent", 42) == 42


def test_config_set_value(temp_config_file):
    """Test setting config values."""
    config = Config(temp_config_file)

    config.set("test_key", "test_value")
    assert config.get("test_key") == "test_value"


def test_config_set_nested(temp_config_file):
    """Test setting nested config values."""
    config = Config(temp_config_file)

    config.set("new.nested.value", 123)
    assert config.get("new.nested.value") == 123


def test_config_save_and_load(temp_config_file):
    """Test saving and loading config."""
    config1 = Config(temp_config_file)
    config1.set("test_key", "test_value")
    config1.set("devices.device1", {"host": "192.168.1.100", "type": "HRU"})

    # Load in new instance
    config2 = Config(temp_config_file)
    assert config2.get("test_key") == "test_value"
    assert config2.get("devices.device1.host") == "192.168.1.100"
    assert config2.get("devices.device1.type") == "HRU"


def test_config_device_management(temp_config_file):
    """Test device configuration management."""
    config = Config(temp_config_file)

    # Add device
    devices = config.get("devices", {})
    devices["living_room"] = {
        "host": "192.168.1.100",
        "type": "HRU",
        "name": "living_room",
    }
    config.set("devices", devices)

    # Verify device
    assert "living_room" in config.get("devices")
    assert config.get("devices.living_room.host") == "192.168.1.100"
    assert config.get("devices.living_room.type") == "HRU"

    # Remove device
    devices = config.get("devices", {})
    del devices["living_room"]
    config.set("devices", devices)

    assert "living_room" not in config.get("devices")


def test_config_zone_management(temp_config_file):
    """Test zone configuration management."""
    config = Config(temp_config_file)

    # Add zone
    zones = config.get("zones", {})
    zones["upstairs"] = {
        "name": "upstairs",
        "devices": ["living_room", "bedroom"],
    }
    config.set("zones", zones)

    # Verify zone
    assert "upstairs" in config.get("zones")
    assert config.get("zones.upstairs.name") == "upstairs"
    assert "living_room" in config.get("zones.upstairs.devices")
    assert "bedroom" in config.get("zones.upstairs.devices")

    # Remove zone
    zones = config.get("zones", {})
    del zones["upstairs"]
    config.set("zones", zones)

    assert "upstairs" not in config.get("zones")


def test_config_persistence(temp_config_file):
    """Test that config persists across instances."""
    # Create and modify config
    config1 = Config(temp_config_file)
    config1.set("connection.timeout", 20.0)
    config1.set("devices.test", {"host": "192.168.1.1", "type": "HRU"})

    # Create new instance and verify
    config2 = Config(temp_config_file)
    assert config2.get("connection.timeout") == 20.0
    assert config2.get("devices.test.host") == "192.168.1.1"


def test_config_invalid_json(temp_config_file):
    """Test handling of invalid JSON in config file."""
    # Write invalid JSON
    with open(temp_config_file, "w") as f:
        f.write("invalid json {]")

    # Should fall back to defaults
    config = Config(temp_config_file)
    assert config.get("connection.type") == "cloud"
    assert config.get("devices") == {}
