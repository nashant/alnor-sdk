"""Unit tests for ModbusClient."""

import pytest
from unittest.mock import AsyncMock, MagicMock, patch

from alnor_sdk.communication.modbus_client import ModbusClient
from alnor_sdk.exceptions import (
    ConnectionError,
    RegisterReadError,
    RegisterWriteError,
)


@pytest.mark.unit
class TestModbusClientInitialization:
    """Tests for ModbusClient initialization."""

    def test_init_with_defaults(self):
        """Test initialization with default parameters."""
        client = ModbusClient(host="192.168.1.100")
        assert client.host == "192.168.1.100"
        assert client.port == ModbusClient.DEFAULT_PORT
        assert client.timeout == ModbusClient.DEFAULT_TIMEOUT
        assert not client.is_connected

    def test_init_with_custom_port(self):
        """Test initialization with custom port."""
        client = ModbusClient(host="192.168.1.100", port=5020)
        assert client.port == 5020

    def test_init_with_custom_timeout(self):
        """Test initialization with custom timeout."""
        client = ModbusClient(host="192.168.1.100", timeout=10.0)
        assert client.timeout == 10.0


@pytest.mark.unit
class TestModbusClientConnection:
    """Tests for ModbusClient connection management."""

    @pytest.mark.asyncio
    async def test_connect_success(self, mock_pymodbus_client):
        """Test successful connection."""
        with patch(
            "alnor_sdk.communication.modbus_client.AsyncModbusTcpClient",
            return_value=mock_pymodbus_client,
        ):
            client = ModbusClient(host="192.168.1.100")
            await client.connect()

            assert client.is_connected
            mock_pymodbus_client.connect.assert_awaited_once()

    @pytest.mark.asyncio
    async def test_connect_failure(self):
        """Test connection failure."""
        mock_client = MagicMock()
        mock_client.connect = AsyncMock(return_value=False)

        with patch(
            "alnor_sdk.communication.modbus_client.AsyncModbusTcpClient",
            return_value=mock_client,
        ):
            client = ModbusClient(host="192.168.1.100")

            with pytest.raises(ConnectionError, match="Failed to connect"):
                await client.connect()

            assert not client.is_connected

    @pytest.mark.asyncio
    async def test_connect_exception(self):
        """Test connection raises exception."""
        mock_client = MagicMock()
        mock_client.connect = AsyncMock(side_effect=Exception("Network error"))

        with patch(
            "alnor_sdk.communication.modbus_client.AsyncModbusTcpClient",
            return_value=mock_client,
        ):
            client = ModbusClient(host="192.168.1.100")

            with pytest.raises(ConnectionError, match="Network error"):
                await client.connect()

    @pytest.mark.asyncio
    async def test_disconnect(self, mock_pymodbus_client):
        """Test disconnection."""
        with patch(
            "alnor_sdk.communication.modbus_client.AsyncModbusTcpClient",
            return_value=mock_pymodbus_client,
        ):
            client = ModbusClient(host="192.168.1.100")
            await client.connect()
            await client.disconnect()

            assert not client.is_connected
            mock_pymodbus_client.close.assert_called_once()

    @pytest.mark.asyncio
    async def test_context_manager(self, mock_pymodbus_client):
        """Test async context manager."""
        with patch(
            "alnor_sdk.communication.modbus_client.AsyncModbusTcpClient",
            return_value=mock_pymodbus_client,
        ):
            client = ModbusClient(host="192.168.1.100")

            async with client:
                assert client.is_connected

            assert not client.is_connected
            mock_pymodbus_client.close.assert_called_once()


@pytest.mark.unit
class TestModbusClientReadOperations:
    """Tests for ModbusClient read operations."""

    @pytest.mark.asyncio
    async def test_read_holding_registers_success(self, mock_pymodbus_client):
        """Test successful read of multiple registers."""
        mock_response = MagicMock()
        mock_response.isError.return_value = False
        mock_response.registers = [235, 180, 50]
        mock_pymodbus_client.read_holding_registers = AsyncMock(
            return_value=mock_response
        )

        with patch(
            "alnor_sdk.communication.modbus_client.AsyncModbusTcpClient",
            return_value=mock_pymodbus_client,
        ):
            client = ModbusClient(host="192.168.1.100")
            await client.connect()

            result = await client.read_holding_registers(40001, count=3)

            assert result == [235, 180, 50]
            mock_pymodbus_client.read_holding_registers.assert_awaited_once_with(
                address=0, count=3, slave=ModbusClient.UNIT_ID
            )

    @pytest.mark.asyncio
    async def test_read_holding_registers_address_conversion(
        self, mock_pymodbus_client
    ):
        """Test that holding register addresses are converted correctly."""
        mock_response = MagicMock()
        mock_response.isError.return_value = False
        mock_response.registers = [100]
        mock_pymodbus_client.read_holding_registers = AsyncMock(
            return_value=mock_response
        )

        with patch(
            "alnor_sdk.communication.modbus_client.AsyncModbusTcpClient",
            return_value=mock_pymodbus_client,
        ):
            client = ModbusClient(host="192.168.1.100")
            await client.connect()

            await client.read_holding_registers(40100, count=1)

            # 40100 - 40001 = 99
            mock_pymodbus_client.read_holding_registers.assert_awaited_once_with(
                address=99, count=1, slave=ModbusClient.UNIT_ID
            )

    @pytest.mark.asyncio
    async def test_read_register_success(self, mock_pymodbus_client):
        """Test successful read of single register."""
        mock_response = MagicMock()
        mock_response.isError.return_value = False
        mock_response.registers = [235]
        mock_pymodbus_client.read_holding_registers = AsyncMock(
            return_value=mock_response
        )

        with patch(
            "alnor_sdk.communication.modbus_client.AsyncModbusTcpClient",
            return_value=mock_pymodbus_client,
        ):
            client = ModbusClient(host="192.168.1.100")
            await client.connect()

            result = await client.read_register(40001)

            assert result == 235

    @pytest.mark.asyncio
    async def test_read_without_connection(self):
        """Test read operation without connection raises error."""
        client = ModbusClient(host="192.168.1.100")

        with pytest.raises(ConnectionError, match="Not connected"):
            await client.read_holding_registers(40001)

    @pytest.mark.asyncio
    async def test_read_modbus_error(self, mock_pymodbus_client):
        """Test read operation with Modbus error."""
        mock_response = MagicMock()
        mock_response.isError.return_value = True
        mock_pymodbus_client.read_holding_registers = AsyncMock(
            return_value=mock_response
        )

        with patch(
            "alnor_sdk.communication.modbus_client.AsyncModbusTcpClient",
            return_value=mock_pymodbus_client,
        ):
            client = ModbusClient(host="192.168.1.100")
            await client.connect()

            with pytest.raises(RegisterReadError, match="Failed to read registers"):
                await client.read_holding_registers(40001, count=3)

    @pytest.mark.asyncio
    async def test_read_exception(self, mock_pymodbus_client):
        """Test read operation raises exception."""
        mock_pymodbus_client.read_holding_registers = AsyncMock(
            side_effect=Exception("Communication error")
        )

        with patch(
            "alnor_sdk.communication.modbus_client.AsyncModbusTcpClient",
            return_value=mock_pymodbus_client,
        ):
            client = ModbusClient(host="192.168.1.100")
            await client.connect()

            with pytest.raises(RegisterReadError, match="Communication error"):
                await client.read_holding_registers(40001)


@pytest.mark.unit
class TestModbusClientWriteOperations:
    """Tests for ModbusClient write operations."""

    @pytest.mark.asyncio
    async def test_write_register_success(self, mock_pymodbus_client):
        """Test successful write to single register."""
        mock_response = MagicMock()
        mock_response.isError.return_value = False
        mock_pymodbus_client.write_register = AsyncMock(return_value=mock_response)

        with patch(
            "alnor_sdk.communication.modbus_client.AsyncModbusTcpClient",
            return_value=mock_pymodbus_client,
        ):
            client = ModbusClient(host="192.168.1.100")
            await client.connect()

            await client.write_register(40001, 100)

            mock_pymodbus_client.write_register.assert_awaited_once_with(
                address=0, value=100, slave=ModbusClient.UNIT_ID
            )

    @pytest.mark.asyncio
    async def test_write_register_address_conversion(self, mock_pymodbus_client):
        """Test that write register addresses are converted correctly."""
        mock_response = MagicMock()
        mock_response.isError.return_value = False
        mock_pymodbus_client.write_register = AsyncMock(return_value=mock_response)

        with patch(
            "alnor_sdk.communication.modbus_client.AsyncModbusTcpClient",
            return_value=mock_pymodbus_client,
        ):
            client = ModbusClient(host="192.168.1.100")
            await client.connect()

            await client.write_register(40050, 200)

            # 40050 - 40001 = 49
            mock_pymodbus_client.write_register.assert_awaited_once_with(
                address=49, value=200, slave=ModbusClient.UNIT_ID
            )

    @pytest.mark.asyncio
    async def test_write_registers_success(self, mock_pymodbus_client):
        """Test successful write to multiple registers."""
        mock_response = MagicMock()
        mock_response.isError.return_value = False
        mock_pymodbus_client.write_registers = AsyncMock(return_value=mock_response)

        with patch(
            "alnor_sdk.communication.modbus_client.AsyncModbusTcpClient",
            return_value=mock_pymodbus_client,
        ):
            client = ModbusClient(host="192.168.1.100")
            await client.connect()

            await client.write_registers(40001, [100, 200, 300])

            mock_pymodbus_client.write_registers.assert_awaited_once_with(
                address=0, values=[100, 200, 300], slave=ModbusClient.UNIT_ID
            )

    @pytest.mark.asyncio
    async def test_write_without_connection(self):
        """Test write operation without connection raises error."""
        client = ModbusClient(host="192.168.1.100")

        with pytest.raises(ConnectionError, match="Not connected"):
            await client.write_register(40001, 100)

    @pytest.mark.asyncio
    async def test_write_modbus_error(self, mock_pymodbus_client):
        """Test write operation with Modbus error."""
        mock_response = MagicMock()
        mock_response.isError.return_value = True
        mock_pymodbus_client.write_register = AsyncMock(return_value=mock_response)

        with patch(
            "alnor_sdk.communication.modbus_client.AsyncModbusTcpClient",
            return_value=mock_pymodbus_client,
        ):
            client = ModbusClient(host="192.168.1.100")
            await client.connect()

            with pytest.raises(RegisterWriteError, match="Failed to write register"):
                await client.write_register(40001, 100)

    @pytest.mark.asyncio
    async def test_write_exception(self, mock_pymodbus_client):
        """Test write operation raises exception."""
        mock_pymodbus_client.write_register = AsyncMock(
            side_effect=Exception("Communication error")
        )

        with patch(
            "alnor_sdk.communication.modbus_client.AsyncModbusTcpClient",
            return_value=mock_pymodbus_client,
        ):
            client = ModbusClient(host="192.168.1.100")
            await client.connect()

            with pytest.raises(RegisterWriteError, match="Communication error"):
                await client.write_register(40001, 100)
