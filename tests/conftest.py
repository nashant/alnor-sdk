"""Pytest configuration and shared fixtures for Alnor SDK tests."""

import os
from typing import Any, Dict, List
from unittest.mock import AsyncMock, MagicMock, Mock

import pytest
from pymodbus.client import AsyncModbusTcpClient

from alnor_sdk.communication.cloud_client import CloudClient
from alnor_sdk.communication.modbus_client import ModbusClient
from alnor_sdk.models import Device

# ============================================================================
# Test Markers
# ============================================================================


def pytest_configure(config):
    """Configure custom pytest markers."""
    config.addinivalue_line("markers", "unit: Unit tests (no external dependencies)")
    config.addinivalue_line("markers", "integration: Integration tests (requires device/network)")
    config.addinivalue_line("markers", "slow: Tests that take significant time")


# ============================================================================
# Sample Data Fixtures
# ============================================================================


@pytest.fixture
def sample_device() -> Device:
    """Provide a sample Device object for testing.

    Returns:
        A Device instance with typical field values.
    """
    return Device(
        device_id="dev123",
        device_name="Test Device",
        product_id="HRU_350",
        serial_number="SN123456789",
        mac_address="00:11:22:33:44:55",
        ip_address="192.168.1.100",
        connection_type="modbus",
    )


@pytest.fixture
def sample_devices() -> List[Device]:
    """Provide a list of sample Device objects for testing.

    Returns:
        A list of Device instances with varying configurations.
    """
    return [
        Device(
            device_id="dev123",
            device_name="Office HRU",
            product_id="HRU_350",
            serial_number="SN123456789",
            mac_address="00:11:22:33:44:55",
            ip_address="192.168.1.100",
            connection_type="modbus",
        ),
        Device(
            device_id="dev456",
            device_name="Kitchen Exhaust",
            product_id="EXH_FAN",
            serial_number="SN987654321",
            mac_address="AA:BB:CC:DD:EE:FF",
            ip_address="192.168.1.101",
            connection_type="cloud",
        ),
    ]


@pytest.fixture
def sample_register_data() -> Dict[int, int]:
    """Provide sample Modbus register data for testing.

    Returns:
        A dictionary mapping register addresses to values.
    """
    return {
        0: 235,  # Indoor temperature (23.5°C)
        1: 180,  # Outdoor temperature (18.0°C)
        2: 2,  # Ventilation mode (Home)
        3: 50,  # Fan speed percentage
        4: 1,  # System state (On)
        5: 0,  # Error code (None)
    }


# ============================================================================
# Mock PyModbus Client Fixtures
# ============================================================================


@pytest.fixture
def mock_pymodbus_client():
    """Provide a mock PyModbus AsyncModbusTcpClient.

    Returns:
        A MagicMock configured to simulate PyModbus client behavior.
    """
    mock = MagicMock(spec=AsyncModbusTcpClient)
    mock.connect = AsyncMock(return_value=True)
    mock.close = AsyncMock()
    mock.connected = True

    # Mock successful read response
    mock_read_response = MagicMock()
    mock_read_response.isError.return_value = False
    mock_read_response.registers = [235, 180, 2, 50, 1, 0]
    mock.read_holding_registers = AsyncMock(return_value=mock_read_response)

    # Mock successful write response
    mock_write_response = MagicMock()
    mock_write_response.isError.return_value = False
    mock.write_register = AsyncMock(return_value=mock_write_response)

    return mock


@pytest.fixture
def mock_pymodbus_client_error():
    """Provide a mock PyModbus client that simulates errors.

    Returns:
        A MagicMock configured to simulate error conditions.
    """
    mock = MagicMock(spec=AsyncModbusTcpClient)
    mock.connect = AsyncMock(return_value=False)
    mock.close = AsyncMock()
    mock.connected = False

    # Mock error response
    mock_error_response = MagicMock()
    mock_error_response.isError.return_value = True
    mock.read_holding_registers = AsyncMock(return_value=mock_error_response)
    mock.write_register = AsyncMock(return_value=mock_error_response)

    return mock


# ============================================================================
# ModbusClient Fixtures
# ============================================================================


@pytest.fixture
def mock_modbus_client():
    """Provide a mock ModbusClient.

    Returns:
        A MagicMock configured to simulate ModbusClient behavior.
    """
    mock = MagicMock(spec=ModbusClient)
    mock.connect = AsyncMock()
    mock.disconnect = AsyncMock()
    mock.is_connected = Mock(return_value=True)
    mock.read_holding_registers = AsyncMock(return_value=[235, 180, 2, 50])
    mock.read_holding_register = AsyncMock(return_value=235)
    mock.write_register = AsyncMock()
    return mock


@pytest.fixture
async def modbus_client_connected(mock_pymodbus_client):
    """Provide a connected ModbusClient instance for testing.

    Args:
        mock_pymodbus_client: The mock PyModbus client fixture.

    Returns:
        A ModbusClient instance with a mocked underlying client.
    """
    client = ModbusClient(host="192.168.1.100", port=502)
    client._client = mock_pymodbus_client
    await client.connect()
    return client


# ============================================================================
# CloudClient Fixtures
# ============================================================================


@pytest.fixture
def mock_aiohttp_session():
    """Provide a mock aiohttp ClientSession.

    Returns:
        A MagicMock configured to simulate aiohttp session behavior.
    """
    mock = MagicMock()
    mock.__aenter__ = AsyncMock(return_value=mock)
    mock.__aexit__ = AsyncMock()

    # Mock successful response
    mock_response = MagicMock()
    mock_response.status = 200
    mock_response.json = AsyncMock(
        return_value={
            "status": "success",
            "data": {"devices": []},
        }
    )
    mock_response.__aenter__ = AsyncMock(return_value=mock_response)
    mock_response.__aexit__ = AsyncMock()

    mock.get = Mock(return_value=mock_response)
    mock.post = Mock(return_value=mock_response)
    mock.put = Mock(return_value=mock_response)
    mock.delete = Mock(return_value=mock_response)

    return mock


@pytest.fixture
def mock_cloud_client():
    """Provide a mock CloudClient.

    Returns:
        A MagicMock configured to simulate CloudClient behavior.
    """
    mock = MagicMock(spec=CloudClient)
    mock.authenticate = AsyncMock()
    mock.get_devices = AsyncMock(return_value=[])
    mock.read_registers = AsyncMock(return_value=[235, 180, 2, 50])
    mock.write_register = AsyncMock()
    return mock


@pytest.fixture
async def cloud_client_authenticated(mock_aiohttp_session):
    """Provide an authenticated CloudClient instance for testing.

    Args:
        mock_aiohttp_session: The mock aiohttp session fixture.

    Returns:
        A CloudClient instance with a mocked session.
    """
    client = CloudClient(username="test@example.com", password="testpass")
    client._session = mock_aiohttp_session
    return client


# ============================================================================
# Environment Configuration
# ============================================================================


@pytest.fixture
def test_env_vars(monkeypatch):
    """Set up test environment variables.

    Args:
        monkeypatch: Pytest monkeypatch fixture.

    Yields:
        A dictionary of test environment variables.
    """
    env_vars = {
        "ALNOR_DEVICE_HOST": "192.168.1.100",
        "ALNOR_CLOUD_USERNAME": "test@example.com",
        "ALNOR_CLOUD_PASSWORD": "testpassword",
    }

    for key, value in env_vars.items():
        monkeypatch.setenv(key, value)

    yield env_vars


@pytest.fixture
def integration_config():
    """Provide configuration for integration tests from environment variables.

    Returns:
        A dictionary with integration test configuration.

    Raises:
        pytest.skip: If required environment variables are not set.
    """
    config = {
        "device_host": os.environ.get("ALNOR_DEVICE_HOST"),
        "cloud_username": os.environ.get("ALNOR_CLOUD_USERNAME"),
        "cloud_password": os.environ.get("ALNOR_CLOUD_PASSWORD"),
    }

    if not all(config.values()):
        pytest.skip(
            "Integration tests require ALNOR_DEVICE_HOST, "
            "ALNOR_CLOUD_USERNAME, and ALNOR_CLOUD_PASSWORD environment variables"
        )

    return config


# ============================================================================
# Async Test Utilities
# ============================================================================


@pytest.fixture(scope="session")
def event_loop_policy():
    """Set the event loop policy for async tests."""
    import asyncio

    return asyncio.get_event_loop_policy()
