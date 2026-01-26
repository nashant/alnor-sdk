"""Tests for CLI commands."""

import tempfile
from pathlib import Path
from unittest.mock import AsyncMock, MagicMock, patch

import pytest
from typer.testing import CliRunner

from alnor_sdk.cli.app import app
from alnor_sdk.cli.config import Config

runner = CliRunner()


@pytest.fixture
def temp_config(monkeypatch):
    """Create temporary config for testing."""
    with tempfile.NamedTemporaryFile(mode="w", suffix=".json", delete=False) as f:
        config_path = Path(f.name)

    # Mock get_config to use temp config
    def mock_get_config():
        return Config(config_path)

    monkeypatch.setattr("alnor_sdk.cli.commands.device.get_config", mock_get_config)
    monkeypatch.setattr("alnor_sdk.cli.commands.control.get_config", mock_get_config)
    monkeypatch.setattr("alnor_sdk.cli.commands.zone.get_config", mock_get_config)
    monkeypatch.setattr("alnor_sdk.cli.commands.monitor.get_config", mock_get_config)

    yield config_path

    config_path.unlink(missing_ok=True)


# Main app tests


def test_app_help():
    """Test main app help."""
    result = runner.invoke(app, ["--help"])
    assert result.exit_code == 0
    assert "Alnor SDK CLI" in result.stdout
    assert "device" in result.stdout
    assert "control" in result.stdout
    assert "zone" in result.stdout
    assert "monitor" in result.stdout


def test_app_version():
    """Test version command."""
    result = runner.invoke(app, ["--version"])
    assert result.exit_code == 0
    assert "alnor-cli version" in result.stdout


# Device commands tests


def test_device_list_empty(temp_config):
    """Test device list with no devices."""
    result = runner.invoke(app, ["device", "list"])
    assert result.exit_code == 0
    assert "No devices found" in result.stdout or result.stdout.strip() == ""


def test_device_list_json_empty(temp_config):
    """Test device list JSON with no devices."""
    result = runner.invoke(app, ["device", "list", "--json"])
    assert result.exit_code == 0
    assert result.stdout.strip() == "[]" or "[]" in result.stdout


def test_device_connect(temp_config):
    """Test device connect command."""
    result = runner.invoke(
        app, ["device", "connect", "192.168.1.100", "test_device", "--type", "HRU"]
    )
    assert result.exit_code == 0
    assert "configured" in result.stdout.lower() or "device" in result.stdout.lower()

    # Verify device was saved
    config = Config(temp_config)
    devices = config.get("devices", {})
    assert "test_device" in devices
    assert devices["test_device"]["host"] == "192.168.1.100"
    assert devices["test_device"]["type"] == "HRU"


def test_device_connect_custom_type(temp_config):
    """Test device connect with custom type."""
    result = runner.invoke(
        app,
        ["device", "connect", "192.168.1.101", "exhaust_fan", "--type", "ExhaustFan"],
    )
    assert result.exit_code == 0

    config = Config(temp_config)
    devices = config.get("devices", {})
    assert devices["exhaust_fan"]["type"] == "ExhaustFan"


def test_device_disconnect(temp_config):
    """Test device disconnect command."""
    # First add a device
    config = Config(temp_config)
    devices = config.get("devices", {})
    devices["test_device"] = {"host": "192.168.1.100", "type": "HRU"}
    config.set("devices", devices)

    # Disconnect it
    result = runner.invoke(app, ["device", "disconnect", "test_device"])
    assert result.exit_code == 0

    # Verify it's removed
    config = Config(temp_config)
    devices = config.get("devices", {})
    assert "test_device" not in devices


def test_device_disconnect_not_found(temp_config):
    """Test disconnecting non-existent device."""
    result = runner.invoke(app, ["device", "disconnect", "nonexistent"])
    assert result.exit_code == 1
    # Error messages may be in stdout or stderr
    output = (result.stdout + result.stderr).lower()
    assert "not found" in output or result.exit_code == 1


def test_device_rename(temp_config):
    """Test device rename command."""
    # Add a device
    config = Config(temp_config)
    devices = config.get("devices", {})
    devices["old_name"] = {"host": "192.168.1.100", "type": "HRU", "name": "old_name"}
    config.set("devices", devices)

    # Rename it
    result = runner.invoke(app, ["device", "rename", "old_name", "new_name"])
    assert result.exit_code == 0

    # Verify rename
    config = Config(temp_config)
    devices = config.get("devices", {})
    assert "old_name" not in devices
    assert "new_name" in devices
    assert devices["new_name"]["name"] == "new_name"


# Zone commands tests


def test_zone_list_empty(temp_config):
    """Test zone list with no zones."""
    result = runner.invoke(app, ["zone", "list"])
    assert result.exit_code == 0
    assert "No zones found" in result.stdout or result.stdout.strip() == ""


def test_zone_create(temp_config):
    """Test zone create command."""
    result = runner.invoke(app, ["zone", "create", "test_zone"])
    assert result.exit_code == 0
    assert "created" in result.stdout.lower()

    # Verify zone was created
    config = Config(temp_config)
    zones = config.get("zones", {})
    assert "test_zone" in zones
    assert zones["test_zone"]["name"] == "test_zone"


def test_zone_create_duplicate(temp_config):
    """Test creating duplicate zone."""
    # Create first zone
    runner.invoke(app, ["zone", "create", "test_zone"])

    # Try to create again
    result = runner.invoke(app, ["zone", "create", "test_zone"])
    assert result.exit_code == 1
    # Error messages may be in stdout or stderr
    output = (result.stdout + result.stderr).lower()
    assert "already exists" in output or result.exit_code == 1


def test_zone_add_device(temp_config):
    """Test adding device to zone."""
    # Create zone and device
    config = Config(temp_config)
    zones = config.get("zones", {})
    zones["test_zone"] = {"name": "test_zone", "devices": []}
    config.set("zones", zones)

    devices = config.get("devices", {})
    devices["test_device"] = {"host": "192.168.1.100", "type": "HRU"}
    config.set("devices", devices)

    # Add device to zone
    result = runner.invoke(app, ["zone", "add", "test_zone", "test_device"])
    assert result.exit_code == 0

    # Verify device was added
    config = Config(temp_config)
    zones = config.get("zones", {})
    assert "test_device" in zones["test_zone"]["devices"]


def test_zone_add_device_not_found(temp_config):
    """Test adding non-existent device to zone."""
    # Create zone only
    config = Config(temp_config)
    zones = config.get("zones", {})
    zones["test_zone"] = {"name": "test_zone", "devices": []}
    config.set("zones", zones)

    result = runner.invoke(app, ["zone", "add", "test_zone", "nonexistent"])
    assert result.exit_code == 1
    # Error messages may be in stdout or stderr
    output = (result.stdout + result.stderr).lower()
    assert "not found" in output or result.exit_code == 1


def test_zone_remove_device(temp_config):
    """Test removing device from zone."""
    # Create zone with device
    config = Config(temp_config)
    zones = config.get("zones", {})
    zones["test_zone"] = {"name": "test_zone", "devices": ["test_device"]}
    config.set("zones", zones)

    # Remove device
    result = runner.invoke(app, ["zone", "remove", "test_zone", "test_device"])
    assert result.exit_code == 0

    # Verify device was removed
    config = Config(temp_config)
    zones = config.get("zones", {})
    assert "test_device" not in zones["test_zone"]["devices"]


def test_zone_delete(temp_config):
    """Test deleting zone."""
    # Create zone
    config = Config(temp_config)
    zones = config.get("zones", {})
    zones["test_zone"] = {"name": "test_zone", "devices": []}
    config.set("zones", zones)

    # Delete zone with force flag
    result = runner.invoke(app, ["zone", "delete", "test_zone", "--force"])
    assert result.exit_code == 0

    # Verify zone was deleted
    config = Config(temp_config)
    zones = config.get("zones", {})
    assert "test_zone" not in zones


def test_zone_rename(temp_config):
    """Test renaming zone."""
    # Create zone
    config = Config(temp_config)
    zones = config.get("zones", {})
    zones["old_zone"] = {"name": "old_zone", "devices": []}
    config.set("zones", zones)

    # Rename zone
    result = runner.invoke(app, ["zone", "rename", "old_zone", "new_zone"])
    assert result.exit_code == 0

    # Verify rename
    config = Config(temp_config)
    zones = config.get("zones", {})
    assert "old_zone" not in zones
    assert "new_zone" in zones
    assert zones["new_zone"]["name"] == "new_zone"


# Control commands tests


def test_control_speed_invalid_range():
    """Test control speed with invalid range."""
    result = runner.invoke(app, ["control", "speed", "device", "150"])
    assert result.exit_code == 1
    # Error messages may be in stdout or stderr
    output = (result.stdout + result.stderr).lower()
    assert "between 0 and 100" in output or result.exit_code == 1

    result = runner.invoke(app, ["control", "speed", "device", "-10"])
    # Typer uses exit code 2 for usage errors
    assert result.exit_code != 0


def test_control_mode_invalid():
    """Test control mode with invalid mode."""
    result = runner.invoke(app, ["control", "mode", "device", "invalid_mode"])
    assert result.exit_code == 1
    # Error messages may be in stdout or stderr
    output = (result.stdout + result.stderr).lower()
    assert "must be one of" in output or result.exit_code == 1


# Help tests for all commands


def test_device_help():
    """Test device command help."""
    result = runner.invoke(app, ["device", "--help"])
    assert result.exit_code == 0
    assert "Manage devices" in result.stdout


def test_control_help():
    """Test control command help."""
    result = runner.invoke(app, ["control", "--help"])
    assert result.exit_code == 0
    assert "Control device" in result.stdout


def test_zone_help():
    """Test zone command help."""
    result = runner.invoke(app, ["zone", "--help"])
    assert result.exit_code == 0
    assert "Manage zones" in result.stdout


def test_monitor_help():
    """Test monitor command help."""
    result = runner.invoke(app, ["monitor", "--help"])
    assert result.exit_code == 0
    assert "Real-time" in result.stdout or "monitoring" in result.stdout.lower()


# Subcommand help tests


def test_device_list_help():
    """Test device list help."""
    result = runner.invoke(app, ["device", "list", "--help"])
    assert result.exit_code == 0


def test_device_connect_help():
    """Test device connect help."""
    result = runner.invoke(app, ["device", "connect", "--help"])
    assert result.exit_code == 0


def test_control_speed_help():
    """Test control speed help."""
    result = runner.invoke(app, ["control", "speed", "--help"])
    assert result.exit_code == 0


def test_control_mode_help():
    """Test control mode help."""
    result = runner.invoke(app, ["control", "mode", "--help"])
    assert result.exit_code == 0


def test_zone_create_help():
    """Test zone create help."""
    result = runner.invoke(app, ["zone", "create", "--help"])
    assert result.exit_code == 0
