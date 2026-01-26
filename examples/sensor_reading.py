"""Sensor reading example."""

import asyncio

from alnor_sdk import AlnorClient, ProductType


async def main():
    """Read sensor values from CO2 and humidity sensors."""
    async with AlnorClient() as client:
        # Connect to CO2 sensor
        print("Connecting to CO2 sensor...")
        co2_sensor = await client.connect(
            device_id="bedroom_co2",
            host="192.168.1.101",  # Replace with your sensor IP
            product_type=ProductType.CO2_SENSOR_VMS,
        )

        # Read CO2 level
        co2_level = await client.read_co2(co2_sensor.device_id)
        print(f"CO2 level: {co2_level} ppm")

        # Connect to humidity sensor
        print("\nConnecting to humidity sensor...")
        humidity_sensor = await client.connect(
            device_id="bathroom_humidity",
            host="192.168.1.102",  # Replace with your sensor IP
            product_type=ProductType.HUMIDITY_SENSOR_VMS,
        )

        # Read temperature and humidity
        temperature, humidity = await client.read_humidity(humidity_sensor.device_id)
        print(f"Temperature: {temperature:.1f}°C")
        print(f"Humidity: {humidity:.1f}%")


if __name__ == "__main__":
    asyncio.run(main())
