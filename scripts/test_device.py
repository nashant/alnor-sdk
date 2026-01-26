"""Test script for real Alnor device at 172.16.0.208"""

import asyncio
import logging
from alnor_sdk import AlnorClient, ProductType

# Enable debug logging to see what's happening
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


async def test_device():
    """Test connection and reading from device."""
    device_ip = "172.16.0.208"

    logger.info(f"Testing device at {device_ip}")

    async with AlnorClient(timeout=5.0) as client:
        # Test 1: Try discovery
        logger.info("\n=== Test 1: Discovery ===")
        devices = await client.discover_devices([device_ip])
        if devices:
            logger.info(f"✓ Device discovered: {devices[0]}")
        else:
            logger.warning("✗ No device found during discovery")

        # Test 2: Try connecting as different device types
        logger.info("\n=== Test 2: Trying different device types ===")

        device_types = [
            ProductType.HEAT_RECOVERY_UNIT,
            ProductType.EXHAUST_FAN,
            ProductType.CO2_SENSOR_VMS,
            ProductType.HUMIDITY_SENSOR_VMS,
        ]

        successful_type = None

        for device_type in device_types:
            try:
                logger.info(f"\nTrying as {device_type.value}...")

                device = await client.connect(
                    device_id="test_device",
                    host=device_ip,
                    product_type=device_type
                )

                # Try to read state
                state = await client.get_state(device.device_id)

                logger.info(f"✓ SUCCESS as {device_type.value}")
                logger.info(f"  Speed: {state.speed}%")
                logger.info(f"  Mode: {state.mode}")
                logger.info(f"  Connected: {state.is_connected}")

                if state.temperature:
                    logger.info(f"  Temperature: {state.temperature}°C")
                if state.indoor_temperature:
                    logger.info(f"  Indoor temp: {state.indoor_temperature}°C")
                if state.outdoor_temperature:
                    logger.info(f"  Outdoor temp: {state.outdoor_temperature}°C")
                if state.exhaust_fan_speed:
                    logger.info(f"  Exhaust fan: {state.exhaust_fan_speed}%")
                if state.supply_fan_speed:
                    logger.info(f"  Supply fan: {state.supply_fan_speed}%")
                if state.filter_days_remaining:
                    logger.info(f"  Filter days: {state.filter_days_remaining}")
                if state.co2_level:
                    logger.info(f"  CO2: {state.co2_level} ppm")
                if state.humidity:
                    logger.info(f"  Humidity: {state.humidity}%")

                successful_type = device_type

                # Disconnect before trying next type
                await client.disconnect(device.device_id)

            except Exception as e:
                logger.error(f"✗ Failed as {device_type.value}: {e}")
                try:
                    await client.disconnect("test_device")
                except:
                    pass

        if successful_type:
            logger.info(f"\n=== Device identified as: {successful_type.value} ===")
        else:
            logger.error("\n=== Could not identify device type ===")


if __name__ == "__main__":
    asyncio.run(test_device())
