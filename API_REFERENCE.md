# API Reference

Complete API reference for the Alnor SDK.

> **⚠️ Testing Status**: Currently tested only with **HRU-PremAir-450** via **Cloud API**. Modbus TCP functionality is untested.

## Table of Contents

- [Main Client](#main-client)
- [Communication Clients](#communication-clients)
- [Controllers](#controllers)
- [Models](#models)
- [Protocols & Type System](#protocols--type-system)
- [Utilities](#utilities)
- [Exceptions](#exceptions)

---

## Main Client

### AlnorClient

High-level client for controlling Alnor devices.

**Import:**
```python
from alnor_sdk import AlnorClient
```

**Constructor:**
```python
AlnorClient(timeout: float = 5.0, product_service: Optional[ProductService] = None)
```

**Parameters:**
- `timeout` (float): Connection timeout in seconds (default: 5.0)
- `product_service` (ProductService, optional): Custom product service instance

**Methods:**

#### `connect(device_id, host, product_type, port=502)`
Connect to a device via Modbus TCP.

```python
device = await client.connect(
    device_id="my_device",
    host="192.168.1.100",
    product_type=ProductType.HEAT_RECOVERY_UNIT,
    port=502  # Optional
)
```

**Returns:** `Device` object

#### `discover_devices(hosts, port=502)`
Discover devices on the network.

```python
devices = await client.discover_devices(
    hosts=["192.168.1.100", "192.168.1.101"],
    port=502
)
```

**Returns:** `List[Device]`

#### `get_state(device_id)`
Get current state of a connected device.

```python
state = await client.get_state("my_device")
print(f"Speed: {state.speed}%, Temp: {state.indoor_temperature}°C")
```

**Returns:** `DeviceState` object

#### `set_speed(device_id, speed)`
Set ventilation speed (0-100%).

```python
await client.set_speed("my_device", 75)
```

**Parameters:**
- `device_id` (str): Device identifier
- `speed` (int): Speed percentage (0-100)

#### `set_mode(device_id, mode)`
Set ventilation mode.

```python
await client.set_mode("my_device", VentilationMode.HOME)
```

**Parameters:**
- `device_id` (str): Device identifier
- `mode` (VentilationMode): Ventilation mode enum

#### `disconnect_all()`
Disconnect from all devices.

```python
await client.disconnect_all()
```

#### `create_zone(name, device_ids)`
Create a zone and assign devices.

```python
zone = await client.create_zone("Living Room", ["device1", "device2"])
```

**Returns:** `Zone` object

#### `set_zone_speed(zone_id, speed)`
Set speed for all devices in a zone.

```python
await client.set_zone_speed("zone_id", 75)
```

---

## Communication Clients

### ModbusClient

Low-level Modbus TCP client for direct register access.

**Import:**
```python
from alnor_sdk.communication import ModbusClient
```

**Constructor:**
```python
ModbusClient(host: str, port: int = 502, timeout: float = 5.0)
```

**Methods:**

#### `connect()`
Establish Modbus TCP connection.

```python
await client.connect()
```

#### `disconnect()`
Close Modbus connection.

```python
await client.disconnect()
```

#### `read_register(address)`
Read a single holding register.

```python
value = await client.read_register(40001)
```

**Parameters:**
- `address` (int): Register address (40001-49999 range)

**Returns:** `int` - Register value

#### `read_holding_registers(start_address, count)`
Read multiple holding registers.

```python
values = await client.read_holding_registers(40001, count=5)
```

**Returns:** `List[int]` - Register values

#### `write_register(address, value)`
Write to a single holding register.

```python
await client.write_register(40100, 100)
```

**Parameters:**
- `address` (int): Register address
- `value` (int): Value to write (0-65535)

#### `write_registers(start_address, values)`
Write to multiple holding registers.

```python
await client.write_registers(40100, [100, 200, 300])
```

### CloudClient

Client for Alnor cloud API.

**Import:**
```python
from alnor_sdk.communication.cloud_client import CloudClient
```

**Constructor:**
```python
CloudClient(username: str = None, password: str = None, timeout: float = 10.0)
```

**Note:** If username/password not provided, loads from `ALNOR_CLOUD_USERNAME` and `ALNOR_CLOUD_PASSWORD` environment variables.

**Methods:**

#### `connect()`
Connect and authenticate with cloud API.

```python
await client.connect()
```

#### `get_bridges()`
Get list of cloud bridges (gateways).

```python
bridges = await client.get_bridges()
# [{"bridgeId": "...", "name": "My Gateway", "status": "online"}]
```

**Returns:** `List[Dict]`

#### `get_devices(bridge_id)`
Get devices for a bridge.

```python
devices = await client.get_devices(bridge_id)
```

**Returns:** `List[Dict]`

#### `read_registers(device_id, registers, max_attempts=20)`
Read registers via cloud API (async operation).

```python
data = await client.read_registers("device_id", [40001, 40002, 40003])
# Returns: {"40001": 235, "40002": 180, "40003": 2}
```

**Returns:** `Dict[str, int]` - Mapping of register addresses to values

#### `write_register(device_id, register, value, max_attempts=20)`
Write register via cloud API (async operation).

```python
await client.write_register("device_id", 40100, 2)
```

---

## Controllers

Controllers provide high-level interfaces for specific device types.

### HeatRecoveryUnitController

Unified controller for heat recovery units. Works with both Modbus TCP and Cloud API through Protocol-based architecture.

**Import:**
```python
from alnor_sdk.controllers import HeatRecoveryUnitController
```

**Constructor:**
```python
HeatRecoveryUnitController(
    client: RegisterClientProtocol,  # ModbusClient or CloudClientAdapter
    device_id: str,
    product_type: str
)
```

**Usage with Modbus TCP:**
```python
modbus = ModbusClient(host="192.168.1.100")
await modbus.connect()
controller = HeatRecoveryUnitController(modbus, "hru_01", "0001c89f")
```

**Usage with Cloud API:**
```python
api = AlnorCloudApi()
await api.connect()
client = CloudClient(api, device_id)
controller = HeatRecoveryUnitController(client, device_id, "0001c89f")
```

**Methods:**

#### `get_state()`
Get comprehensive device state.

```python
state = await controller.get_state()
print(f"Indoor: {state.indoor_temperature}°C")
print(f"Outdoor: {state.outdoor_temperature}°C")
print(f"Filter days: {state.filter_days_remaining}")
```

**Returns:** `DeviceState` with all HRU fields populated

#### `set_speed(speed)`
Set ventilation speed.

```python
await controller.set_speed(75)  # 0-100%
```

#### `reset_filter_timer()`
Reset air filter replacement timer.

```python
await controller.reset_filter_timer()
```

### ExhaustFanController

**Import:**
```python
from alnor_sdk.controllers import ExhaustFanController
```

Similar to HeatRecoveryUnitController but for exhaust fan devices.

### SensorController

**Import:**
```python
from alnor_sdk.controllers import SensorController
```

**Methods:**

#### `get_state()`
Read sensor values (CO2 or humidity).

```python
state = await controller.get_state()
print(f"CO2: {state.co2_level} ppm")  # For CO2 sensors
print(f"Temp: {state.temperature}°C")  # For humidity sensors
print(f"Humidity: {state.humidity}%")  # For humidity sensors
```

### CloudClient

Register-based cloud client that works identically to ModbusClient with device controllers.

**Import:**
```python
from alnor_sdk.communication import CloudClient
```

**Constructor:**
```python
CloudClient(api: AlnorCloudApi, device_id: str)
```

**Usage with controllers:**
```python
# Connect to cloud API
api = AlnorCloudApi()
await api.connect()

# Get devices
bridges = await api.get_bridges()
devices = await api.get_devices(bridges[0]["bridgeId"])
device_id = devices[0]["deviceId"]

# Create register-based client for specific device
client = CloudClient(api, device_id)

# Use with unified controller (same as ModbusClient!)
controller = HeatRecoveryUnitController(client, device_id, product_id)
state = await controller.get_state()
```

> **Note**: `HeatRecoveryUnitController` works with both `ModbusClient` and `CloudClient` through Protocol-based architecture.

### AlnorCloudApi

Low-level HTTP API client for authentication, bridges, devices, and zones.

**Import:**
```python
from alnor_sdk.communication import AlnorCloudApi
```

**Constructor:**
```python
AlnorCloudApi(
    username: str | None = None,  # Loads from ALNOR_CLOUD_USERNAME env var
    password: str | None = None,  # Loads from ALNOR_CLOUD_PASSWORD env var
    timeout: float = 10.0
)
```

**Key Methods:**
- `async connect()` - Authenticate with cloud API
- `async get_bridges()` - List user's gateways
- `async get_devices(bridge_id: str)` - List devices on gateway
- `async get_zones(bridge_id: str)` - List zones
- `async read_registers(device_id: str, addresses: list[int])` - Raw register read
- `async write_register(device_id: str, address: int, value: int)` - Raw register write

---

## Models

### Device

Represents a physical Alnor device.

**Import:**
```python
from alnor_sdk.models import Device
```

**Fields:**
- `device_id` (str): Unique device identifier
- `device_name` (str, optional): Human-readable name
- `product_id` (str, optional): Product model identifier
- `serial_number` (str, optional): Device serial number
- `mac_address` (str, optional): MAC address
- `ip_address` (str, optional): IP address
- `connection_type` (str): "modbus" or "cloud"

### DeviceState

Current operational state of a device.

**Import:**
```python
from alnor_sdk.models import DeviceState
```

**Fields:**
- `device_id` (str): Device identifier
- `speed` (int, optional): Current speed (0-100%)
- `mode` (VentilationMode, optional): Current ventilation mode
- `is_connected` (bool): Connection status
- `indoor_temperature` (float, optional): Indoor temp (°C)
- `outdoor_temperature` (float, optional): Outdoor temp (°C)
- `exhaust_temperature` (float, optional): Exhaust air temp (°C)
- `supply_temperature` (float, optional): Supply air temp (°C)
- `exhaust_fan_speed` (int, optional): Exhaust fan speed (%)
- `supply_fan_speed` (int, optional): Supply fan speed (%)
- `filter_days_remaining` (int, optional): Days until filter replacement
- `co2_level` (int, optional): CO2 concentration (ppm)
- `temperature` (float, optional): Sensor temperature (°C)
- `humidity` (float, optional): Relative humidity (%)
- `bypass_position` (int, optional): Bypass damper position (%)
- `bypass_mode` (int, optional): Bypass mode
- `preheater_demand` (int, optional): Preheater demand (%)
- `preheater_available` (bool, optional): Preheater availability
- `fault_status` (int, optional): Fault status code
- `fault_code` (int, optional): Fault code

### VentilationMode

Enumeration of ventilation modes.

**Import:**
```python
from alnor_sdk.models import VentilationMode
```

**Values:**
- `VentilationMode.STANDBY` - Standby/off
- `VentilationMode.AWAY` - Away/minimum ventilation
- `VentilationMode.HOME` - Normal/home mode
- `VentilationMode.HOME_PLUS` - Enhanced home mode
- `VentilationMode.AUTO` - Automatic mode
- `VentilationMode.PARTY` - Party/boost mode
- `VentilationMode.NOTHING` - Unknown/invalid mode

**Methods:**

#### `to_register_value()`
Get Modbus register value for the mode.

```python
value = VentilationMode.HOME.to_register_value()  # Returns 3
```

#### `from_register_value(value)`
Create mode from register value.

```python
mode = VentilationMode.from_register_value(2)  # Returns VentilationMode.HOME
```

### ProductType

Enumeration of device categories.

**Import:**
```python
from alnor_sdk.models import ProductType
```

**Values:**
- `ProductType.EXHAUST_FAN`
- `ProductType.HEAT_RECOVERY_UNIT`
- `ProductType.CO2_SENSOR_VMI`
- `ProductType.CO2_SENSOR_VMS`
- `ProductType.HUMIDITY_SENSOR_VMI`
- `ProductType.HUMIDITY_SENSOR_VMS`
- `ProductType.BRIDGE`

### Zone

Represents a group of devices.

**Import:**
```python
from alnor_sdk.models import Zone
```

**Fields:**
- `zone_id` (str): Unique zone identifier
- `name` (str): Zone name
- `device_ids` (List[str]): List of device IDs in the zone

---

## Protocols & Type System

The SDK uses Python 3.13+ modern type system features for structural subtyping and type safety.

### RegisterClientProtocol

Protocol that defines the interface for device communication clients.

**Import:**
```python
from alnor_sdk.protocols import RegisterClientProtocol
```

**Methods:**
- `async read_register(address: int) -> int` - Read single register
- `async read_registers_batch(addresses: list[int]) -> dict[int, int]` - Read multiple registers
- `async write_register(address: int, value: int) -> None` - Write to register

Both `ModbusClient` and `CloudClientAdapter` implement this protocol, allowing controllers to work with either client type without explicit type checking.

### Type Guards

Type guard functions for runtime type narrowing.

**Import:**
```python
from alnor_sdk.type_guards import is_modbus_client, is_cloud_client
```

**Functions:**
- `is_modbus_client(client: object) -> TypeIs[ModbusClient]` - Check if client is ModbusClient
- `is_cloud_client(client: object) -> TypeIs[CloudClient]` - Check if client is CloudClient

### TypedDict Structures

TypedDict definitions for cloud API responses.

**Import:**
```python
from alnor_sdk.types import BridgeInfo, DeviceInfo, ZoneInfo
```

**BridgeInfo:**
- `bridgeId` (str): Bridge UUID
- `name` (str): Bridge name
- `status` (str): "online" or "offline"
- `macAddress` (str): MAC address

**DeviceInfo:**
- `deviceId` (str): Device UUID
- `name` (str): Device name
- `productId` (str): Product identifier
- `serialNumber` (str): Serial number
- `status` (str): "online" or "offline"

**ZoneInfo:**
- `zoneId` (str): Zone UUID
- `name` (str): Zone name
- `deviceIds` (list[str]): List of device UUIDs

---

## Utilities

### Constants

**Import:**
```python
from alnor_sdk.utils import (
    TEMPERATURE_SCALE_FACTOR,
    MODBUS_HOLDING_REGISTER_OFFSET,
    DEFAULT_POLLING_INTERVAL,
    MODE_VALUE_AWAY,
    # ... etc
)
```

### Conversion Functions

**Import:**
```python
from alnor_sdk.utils import (
    raw_temp_to_celsius,
    celsius_to_raw_temp,
    holding_register_to_modbus_address,
    speed_to_mode_value,
    mode_value_to_speed_range
)
```

#### `raw_temp_to_celsius(raw_value)`
Convert raw temperature value to Celsius.

```python
celsius = raw_temp_to_celsius(235)  # Returns 23.5
```

#### `celsius_to_raw_temp(celsius)`
Convert Celsius to raw device value.

```python
raw = celsius_to_raw_temp(23.5)  # Returns 235
```

#### `speed_to_mode_value(speed)`
Convert speed percentage to mode value.

```python
mode = speed_to_mode_value(75)  # Returns 3 (Boost mode)
```

#### `holding_register_to_modbus_address(register_address)`
Convert holding register address to Modbus address.

```python
modbus_addr = holding_register_to_modbus_address(40001)  # Returns 0
```

---

## Exceptions

All exceptions inherit from `AlnorException`.

**Import:**
```python
from alnor_sdk.exceptions import (
    AlnorException,
    ConnectionError,
    DeviceNotFoundError,
    CommandTimeoutError,
    RegisterReadError,
    RegisterWriteError,
    CloudAuthenticationError,
)
```

### AlnorException
Base exception for all SDK errors.

### ConnectionError
Raised when connection to device or cloud fails.

### DeviceNotFoundError
Raised when requested device is not found.

### CommandTimeoutError
Raised when an operation times out.

### RegisterReadError
Raised when reading Modbus registers fails.

### RegisterWriteError
Raised when writing Modbus registers fails.

### CloudAuthenticationError
Raised when cloud authentication fails.

**Attributes:**
- `error_code` (int): API error code
- `message` (str): Error description

---

## Type Hints

The SDK uses comprehensive type hints. For type checking:

```python
from alnor_sdk import AlnorClient, Device, DeviceState
from typing import List

async def my_function() -> DeviceState:
    client: AlnorClient = AlnorClient()
    device: Device = await client.connect(...)
    state: DeviceState = await client.get_state(device.device_id)
    return state
```

---

## See Also

- [Quick Start Guide](QUICKSTART.md) - Get started in 5 minutes
- [README](README.md) - Main documentation
- [SECURITY](SECURITY.md) - Security best practices
- [Examples](examples/) - Complete usage examples
