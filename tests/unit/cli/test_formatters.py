"""Tests for CLI formatters."""

import json
import sys
from io import StringIO

import pytest

from alnor_sdk.cli.formatters import (
    JsonFormatter,
    SimpleFormatter,
    TableFormatter,
    get_formatter,
)


@pytest.fixture
def sample_devices():
    """Sample device data."""
    return [
        {
            "device_id": "living_room",
            "name": "Living Room MVHR",
            "type": "HRU",
            "connected": True,
            "speed": 75,
        },
        {
            "device_id": "bedroom",
            "name": "Bedroom Exhaust",
            "type": "ExhaustFan",
            "connected": False,
            "speed": 50,
        },
    ]


@pytest.fixture
def sample_device_state():
    """Sample device state data."""
    return {
        "name": "Living Room MVHR",
        "type": "HRU",
        "mode": "AUTO",
        "speed": 75,
        "indoor_temp": 21.5,
        "outdoor_temp": 12.3,
        "exhaust_temp": 18.7,
        "supply_temp": 20.1,
        "co2": 650,
        "humidity": 45,
        "filter_days": 45,
        "faults": [],
    }


@pytest.fixture
def sample_zones():
    """Sample zone data."""
    return [
        {
            "zone_id": "upstairs",
            "name": "Upstairs Zone",
            "devices": ["living_room", "bedroom"],
        },
        {
            "zone_id": "downstairs",
            "name": "Downstairs Zone",
            "devices": ["kitchen"],
        },
    ]


# TableFormatter tests


def test_table_formatter_device_list(sample_devices, capsys):
    """Test table formatter for device list."""
    formatter = TableFormatter()
    formatter.format_device_list(sample_devices)
    captured = capsys.readouterr()

    assert "living_room" in captured.out
    assert "Living Room MVHR" in captured.out
    assert "HRU" in captured.out
    assert "bedroom" in captured.out


def test_table_formatter_empty_device_list(capsys):
    """Test table formatter with empty device list."""
    formatter = TableFormatter()
    formatter.format_device_list([])
    captured = capsys.readouterr()

    assert "No devices found" in captured.out


def test_table_formatter_device_status(sample_device_state, capsys):
    """Test table formatter for device status."""
    formatter = TableFormatter()
    formatter.format_device_status("living_room", sample_device_state)
    captured = capsys.readouterr()

    assert "Living Room MVHR" in captured.out
    assert "AUTO" in captured.out
    assert "75" in captured.out
    assert "21.5" in captured.out


def test_table_formatter_zone_list(sample_zones, capsys):
    """Test table formatter for zone list."""
    formatter = TableFormatter()
    formatter.format_zone_list(sample_zones)
    captured = capsys.readouterr()

    assert "upstairs" in captured.out
    assert "Upstairs Zone" in captured.out
    assert "downstairs" in captured.out


def test_table_formatter_empty_zone_list(capsys):
    """Test table formatter with empty zone list."""
    formatter = TableFormatter()
    formatter.format_zone_list([])
    captured = capsys.readouterr()

    assert "No zones found" in captured.out


# JsonFormatter tests


def test_json_formatter_device_list(sample_devices, capsys):
    """Test JSON formatter for device list."""
    formatter = JsonFormatter()
    formatter.format_device_list(sample_devices)
    captured = capsys.readouterr()

    data = json.loads(captured.out)
    assert len(data) == 2
    assert data[0]["device_id"] == "living_room"
    assert data[1]["device_id"] == "bedroom"


def test_json_formatter_device_status(sample_device_state, capsys):
    """Test JSON formatter for device status."""
    formatter = JsonFormatter()
    formatter.format_device_status("living_room", sample_device_state)
    captured = capsys.readouterr()

    data = json.loads(captured.out)
    assert data["device_id"] == "living_room"
    assert data["mode"] == "AUTO"
    assert data["speed"] == 75
    assert data["indoor_temp"] == 21.5


def test_json_formatter_zone_list(sample_zones, capsys):
    """Test JSON formatter for zone list."""
    formatter = JsonFormatter()
    formatter.format_zone_list(sample_zones)
    captured = capsys.readouterr()

    data = json.loads(captured.out)
    assert len(data) == 2
    assert data[0]["zone_id"] == "upstairs"
    assert data[1]["zone_id"] == "downstairs"


def test_json_formatter_zone_status(capsys):
    """Test JSON formatter for zone status."""
    formatter = JsonFormatter()
    zone_data = {
        "name": "Upstairs Zone",
        "devices": ["living_room", "bedroom"],
    }
    formatter.format_zone_status("upstairs", zone_data)
    captured = capsys.readouterr()

    data = json.loads(captured.out)
    assert data["zone_id"] == "upstairs"
    assert data["name"] == "Upstairs Zone"
    assert "living_room" in data["devices"]


# SimpleFormatter tests


def test_simple_formatter_device_list(sample_devices, capsys):
    """Test simple formatter for device list."""
    formatter = SimpleFormatter()
    formatter.format_device_list(sample_devices)
    captured = capsys.readouterr()

    lines = captured.out.strip().split("\n")
    assert len(lines) == 2
    assert "living_room" in lines[0]
    assert "bedroom" in lines[1]


def test_simple_formatter_empty_device_list(capsys):
    """Test simple formatter with empty device list."""
    formatter = SimpleFormatter()
    formatter.format_device_list([])
    captured = capsys.readouterr()

    assert "No devices found" in captured.out


def test_simple_formatter_device_status(sample_device_state, capsys):
    """Test simple formatter for device status."""
    formatter = SimpleFormatter()
    formatter.format_device_status("living_room", sample_device_state)
    captured = capsys.readouterr()

    assert "Device: living_room" in captured.out
    assert "Mode: AUTO" in captured.out
    assert "Speed: 75%" in captured.out


def test_simple_formatter_zone_list(sample_zones, capsys):
    """Test simple formatter for zone list."""
    formatter = SimpleFormatter()
    formatter.format_zone_list(sample_zones)
    captured = capsys.readouterr()

    lines = captured.out.strip().split("\n")
    assert len(lines) == 2
    assert "upstairs" in lines[0]
    assert "downstairs" in lines[1]


# get_formatter tests


def test_get_formatter_json():
    """Test get_formatter with JSON flag."""
    formatter = get_formatter(force_json=True)
    assert isinstance(formatter, JsonFormatter)


def test_get_formatter_simple():
    """Test get_formatter with simple flag."""
    formatter = get_formatter(force_simple=True)
    assert isinstance(formatter, SimpleFormatter)


def test_get_formatter_terminal(monkeypatch):
    """Test get_formatter in terminal."""
    monkeypatch.setattr(sys.stdout, "isatty", lambda: True)
    formatter = get_formatter()
    assert isinstance(formatter, TableFormatter)


def test_get_formatter_pipe(monkeypatch):
    """Test get_formatter when piped."""
    monkeypatch.setattr(sys.stdout, "isatty", lambda: False)
    formatter = get_formatter()
    assert isinstance(formatter, SimpleFormatter)


def test_get_formatter_json_overrides_terminal(monkeypatch):
    """Test that JSON flag overrides terminal detection."""
    monkeypatch.setattr(sys.stdout, "isatty", lambda: True)
    formatter = get_formatter(force_json=True)
    assert isinstance(formatter, JsonFormatter)
