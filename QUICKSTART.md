# Quick Start Guide

This guide will get you up and running with the Alnor SDK in 5 minutes.

> **⚠️ Note**: This SDK is currently tested only with **HRU-PremAir-450** via **Cloud API**. Modbus TCP functionality is untested.

## Installation

```bash
# Basic installation
pip install alnor-sdk

# For development
pip install alnor-sdk[dev]
```

## Your First Connection

### Option 1: Local Modbus TCP (Fastest)

If your device is on your local network with Modbus TCP enabled:

```python
import asyncio
from alnor_sdk import AlnorClient, ProductType

async def main():
    # Create client
    async with AlnorClient() as client:
        # Connect to device
        device = await client.connect(
            device_id="my_hru",
            host="192.168.1.100",  # Your device's IP
            product_type=ProductType.HEAT_RECOVERY_UNIT
        )

        # Get current state
        state = await client.get_state(device.device_id)
        print(f"🌡️  Indoor: {state.indoor_temperature}°C")
        print(f"💨 Speed: {state.speed}%")
        print(f"🔧 Mode: {state.mode.value}")

        # Set ventilation speed
        await client.set_speed(device.device_id, 75)
        print("✅ Speed set to 75%")

asyncio.run(main())
```

### Option 2: Cloud API (Works Anywhere)

If you use the Alnor mobile app, you can control devices via the cloud:

**Step 1:** Set environment variables:
```bash
export ALNOR_CLOUD_USERNAME=your_email@example.com
export ALNOR_CLOUD_PASSWORD=your_password
```

**Step 2:** Run the code:
```python
import asyncio
from alnor_sdk.communication import AlnorCloudApi, CloudClient
from alnor_sdk.controllers import HeatRecoveryUnitController
from alnor_sdk.models.enums import VentilationMode

async def main():
    # Connect to cloud API (credentials loaded from environment variables)
    async with AlnorCloudApi() as api:
        await api.connect()

        # Get your bridges (gateways)
        bridges = await api.get_bridges()
        print(f"Found {len(bridges)} bridge(s)")

        # Get devices
        bridge_id = bridges[0]["bridgeId"]
        devices = await api.get_devices(bridge_id)
        device_id = devices[0]["deviceId"]
        product_id = devices[0]["productId"]
        print(f"Found device: {devices[0].get('name', 'Unnamed')}")

        # Create register-based client and controller
        client = CloudClient(api, device_id)
        controller = HeatRecoveryUnitController(client, device_id, product_id)

        # Get state
        state = await controller.get_state()
        print(f"🌡️  Indoor: {state.indoor_temperature}°C")
        print(f"💨 Speed: {state.speed}%")

        # Set mode
        await controller.set_mode(VentilationMode.HOME)
        print("✅ Set to HOME mode")

asyncio.run(main())
```

## Common Operations

### Discover Devices on Network

```python
from alnor_sdk import AlnorClient

async with AlnorClient() as client:
    # Scan IP range
    devices = await client.discover_devices([
        "192.168.1.100",
        "192.168.1.101",
        "192.168.1.102"
    ])

    for device in devices:
        print(f"Found: {device.device_id} at {device.ip_address}")
```

### Read Sensor Data

```python
from alnor_sdk import AlnorClient, ProductType

async with AlnorClient() as client:
    device = await client.connect(
        device_id="co2_sensor",
        host="192.168.1.101",
        product_type=ProductType.CO2_SENSOR_VMS
    )

    state = await client.get_state(device.device_id)
    print(f"CO2: {state.co2_level} ppm")
```

### Set Ventilation Modes

```python
from alnor_sdk import AlnorClient, ProductType, VentilationMode

async with AlnorClient() as client:
    device = await client.connect(
        device_id="my_device",
        host="192.168.1.100",
        product_type=ProductType.HEAT_RECOVERY_UNIT
    )

    # Set by mode
    await client.set_mode(device.device_id, VentilationMode.AWAY)

    # Or set by speed percentage (0-100)
    await client.set_speed(device.device_id, 50)  # 50% = HOME mode
```

## Device Types

The SDK supports these Alnor devices:

| Device Type | ProductType Enum | Features |
|-------------|------------------|----------|
| Exhaust Fans | `EXHAUST_FAN` | Speed control |
| Heat Recovery Units | `HEAT_RECOVERY_UNIT` | Speed, temperatures, bypass, filter |
| CO2 Sensors | `CO2_SENSOR_VMI`, `CO2_SENSOR_VMS` | CO2 level (read-only) |
| Humidity Sensors | `HUMIDITY_SENSOR_VMI`, `HUMIDITY_SENSOR_VMS` | Temperature, humidity (read-only) |

## Troubleshooting

### "Connection refused" Error
- **Local Modbus**: Check that port 502 is open on the device
- **Cloud API**: Verify environment variables are set correctly

### "Device not found"
- Check the IP address is correct
- Ensure device is powered on and connected to network
- Try pinging the device: `ping 192.168.1.100`

### "Authentication failed" (Cloud)
- Verify credentials work in the Alnor mobile app
- Check environment variables are set correctly
- Ensure no extra spaces in credentials

### Import Errors
```bash
# Reinstall with all dependencies
pip install --upgrade alnor-sdk
```

## Next Steps

- **Full Examples**: See the `examples/` directory for complete examples
- **API Reference**: See the main [README.md](README.md) for detailed API docs
- **Security**: Read [SECURITY.md](SECURITY.md) for credential management
- **Testing**: Check `tests/` directory for test examples

## Getting Help

- **GitHub Issues**: https://github.com/yourusername/alnor-sdk/issues
- **Documentation**: See [README.md](README.md)

## Common Patterns

### Error Handling

```python
from alnor_sdk import AlnorClient
from alnor_sdk.exceptions import ConnectionError, RegisterReadError

async with AlnorClient() as client:
    try:
        device = await client.connect(
            device_id="my_device",
            host="192.168.1.100",
            product_type=ProductType.HEAT_RECOVERY_UNIT
        )
        state = await client.get_state(device.device_id)
    except ConnectionError as e:
        print(f"Failed to connect: {e}")
    except RegisterReadError as e:
        print(f"Failed to read registers: {e}")
```

### Async Context Managers

Always use `async with` for automatic cleanup:

```python
# ✅ Good - Auto cleanup
async with AlnorClient() as client:
    # ... use client

# ❌ Bad - Manual cleanup required
client = AlnorClient()
await client.connect(...)
# ... use client
await client.disconnect_all()  # Easy to forget!
```

### Multiple Devices

```python
async with AlnorClient() as client:
    # Connect to multiple devices
    hru = await client.connect("hru", "192.168.1.100", ProductType.HEAT_RECOVERY_UNIT)
    sensor = await client.connect("sensor", "192.168.1.101", ProductType.CO2_SENSOR_VMS)

    # Control them independently
    await client.set_speed("hru", 75)
    state = await client.get_state("sensor")
    print(f"CO2: {state.co2_level} ppm")
```

Now you're ready to control your Alnor devices! 🚀
