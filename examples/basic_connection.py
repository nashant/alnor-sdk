"""Basic connection and control example."""

import asyncio

from alnor_sdk import AlnorClient, ProductType


async def main():
    """Connect to device and control speed."""
    async with AlnorClient() as client:
        # Connect to a heat recovery unit
        device = await client.connect(
            device_id="my_hrv",
            host="192.168.1.100",  # Replace with your device IP
            product_type=ProductType.HEAT_RECOVERY_UNIT,
        )

        print(f"Connected to device: {device.device_id}")

        # Get current state
        state = await client.get_state(device.device_id)
        print(f"\nCurrent state:")
        print(f"  Speed: {state.speed}%")
        print(f"  Mode: {state.mode}")
        print(f"  Indoor temperature: {state.indoor_temperature}°C")
        print(f"  Outdoor temperature: {state.outdoor_temperature}°C")

        # Set speed to 75%
        print(f"\nSetting speed to 75%...")
        await client.set_speed(device.device_id, 75)

        # Read updated state
        state = await client.get_state(device.device_id)
        print(f"New speed: {state.speed}%")


if __name__ == "__main__":
    asyncio.run(main())
