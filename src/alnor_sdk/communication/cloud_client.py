"""Cloud client for register-based device communication.

This client wraps AlnorCloudApi and provides a register-based interface
compatible with RegisterClientProtocol, allowing it to work identically
to ModbusClient with device controllers.
"""

from .alnor_cloud_api import AlnorCloudApi


class CloudClient:
    """Register-based cloud client for device control.

    This client wraps AlnorCloudApi and associates it with a specific device_id,
    providing a register-based interface that matches the RegisterClientProtocol.

    This allows device controllers to work with both ModbusClient and CloudClient
    through a unified interface.

    Attributes:
        api: Underlying AlnorCloudApi instance
        device_id: Cloud device identifier (UUID)

    Example:
        ```python
        from alnor_sdk.communication import AlnorCloudApi, CloudClient
        from alnor_sdk.controllers import HeatRecoveryUnitController

        # Create and connect to API
        api = AlnorCloudApi()
        await api.connect()

        # Get devices
        bridges = await api.get_bridges()
        devices = await api.get_devices(bridges[0]["bridgeId"])
        device_id = devices[0]["deviceId"]

        # Create register-based client for specific device
        client = CloudClient(api, device_id)

        # Use with controller (same as ModbusClient)
        controller = HeatRecoveryUnitController(client, device_id, product_type)
        state = await controller.get_state()
        ```
    """

    def __init__(self, api: AlnorCloudApi, device_id: str):
        """Initialize cloud client.

        Args:
            api: Connected AlnorCloudApi instance
            device_id: Cloud device identifier (UUID)
        """
        self.api = api
        self.device_id = device_id

    async def read_register(self, address: int) -> int:
        """Read a single register value.

        Args:
            address: Register address (40001-49999 for holding registers)

        Returns:
            Register value (0-65535)

        Raises:
            RegisterReadError: If read operation fails
            ConnectionError: If not connected to cloud
        """
        data = await self.api.read_registers(self.device_id, [address])
        # Cloud API returns str keys
        return int(data[str(address)])

    async def read_registers_batch(self, addresses: list[int]) -> dict[int, int]:
        """Read multiple registers efficiently in a single cloud API call.

        Args:
            addresses: List of register addresses to read

        Returns:
            Dictionary mapping register address (int) to value (int)

        Raises:
            RegisterReadError: If any read operation fails
            ConnectionError: If not connected to cloud
        """
        data = await self.api.read_registers(self.device_id, addresses)
        # Convert string keys to int keys
        return {int(addr): int(value) for addr, value in data.items()}

    async def write_register(self, address: int, value: int) -> None:
        """Write a value to a single register.

        Args:
            address: Register address (40001-49999 for holding registers)
            value: Value to write (0-65535)

        Raises:
            RegisterWriteError: If write operation fails
            ConnectionError: If not connected to cloud
        """
        await self.api.write_register(self.device_id, address, value)
