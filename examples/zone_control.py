"""Zone management and control example."""

import asyncio
from alnor_sdk import AlnorClient, ProductType


async def main():
    """Create zones and control multiple devices together."""
    async with AlnorClient() as client:
        # Connect to multiple devices
        print("Connecting to devices...")

        device1 = await client.connect(
            device_id="living_room",
            host="192.168.1.100",
            product_type=ProductType.HEAT_RECOVERY_UNIT
        )

        device2 = await client.connect(
            device_id="bedroom",
            host="192.168.1.101",
            product_type=ProductType.EXHAUST_FAN
        )

        print(f"Connected to {device1.device_id} and {device2.device_id}")

        # Create zone
        zone = await client.create_zone("upstairs", "Upstairs Zone")
        print(f"\nCreated zone: {zone.name}")

        # Add devices to zone
        await client.add_device_to_zone(zone.zone_id, device1.device_id)
        await client.add_device_to_zone(zone.zone_id, device2.device_id)
        print(f"Added {len(zone.device_ids)} devices to zone")

        # Control all devices in zone
        print("\nSetting zone speed to 60%...")
        await client.control_zone(zone.zone_id, speed=60)

        # Check states
        for device_id in zone.device_ids:
            state = await client.get_state(device_id)
            print(f"  {device_id}: {state.speed}%")


if __name__ == "__main__":
    asyncio.run(main())
