"""Example: Managing zones and assigning devices to zones."""

import asyncio
import os
import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from alnor_sdk.communication.cloud_client import CloudClient


async def zone_management_example():
    """Demonstrate zone management operations."""
    # Load credentials from environment variables
    username = os.getenv("ALNOR_CLOUD_USERNAME")
    password = os.getenv("ALNOR_CLOUD_PASSWORD")

    if not username or not password:
        print(
            "Error: ALNOR_CLOUD_USERNAME and ALNOR_CLOUD_PASSWORD environment variables must be set"
        )
        sys.exit(1)

    async with CloudClient(username, password) as client:
        # Get bridge
        bridges = await client.get_bridges()
        bridge_id = bridges[0]["bridgeId"]
        bridge_name = bridges[0].get("name", "Unnamed")

        print(f"Managing zones on bridge: {bridge_name}")
        print("=" * 60)

        # List existing zones
        print("\n1. List existing zones:")
        zones = await client.list_zones(bridge_id)
        for zone in zones:
            print(f"   - {zone.get('name', 'Unnamed')} (ID: {zone.get('zoneId')})")

        # Create a new zone
        print("\n2. Create a new zone called 'Living Room':")
        new_zone = await client.create_zone(bridge_id, "Living Room")
        zone_id = new_zone.get("zoneId")
        print(f"   ✓ Created zone with ID: {zone_id}")

        # List zones again
        print("\n3. List zones after creation:")
        zones = await client.list_zones(bridge_id)
        for zone in zones:
            print(f"   - {zone.get('name', 'Unnamed')} (ID: {zone.get('zoneId')})")

        # Get first device
        devices = await client.get_devices(bridge_id)
        if devices:
            device = devices[0]
            device_id = device["deviceId"]
            device_name = device.get("name", "Unnamed")
            current_zone = device.get("zoneId", "default")

            print(f"\n4. Assign device '{device_name}' to 'Living Room' zone:")
            print(f"   Current zone: {current_zone}")
            await client.set_device_zone(device_id, zone_id)
            print(f"   ✓ Device assigned to: {zone_id}")

            # Verify the assignment
            devices = await client.get_devices(bridge_id)
            device = devices[0]
            new_zone = device.get("zoneId", "?")
            print(f"   Verified zone: {new_zone}")

            # Move device back to original zone
            print(f"\n5. Move device back to original zone:")
            await client.set_device_zone(device_id, current_zone)
            print(f"   ✓ Device moved back to: {current_zone}")

        # Rename the zone
        print("\n6. Rename 'Living Room' to 'Main Living Area':")
        updated_zone = await client.update_zone(bridge_id, zone_id, "Main Living Area")
        print(f"   ✓ Zone renamed to: {updated_zone.get('name')}")

        # Delete the zone
        print("\n7. Delete the test zone:")
        await client.delete_zone(bridge_id, zone_id)
        print(f"   ✓ Zone deleted")

        # List final zones
        print("\n8. Final zone list:")
        zones = await client.list_zones(bridge_id)
        for zone in zones:
            print(f"   - {zone.get('name', 'Unnamed')} (ID: {zone.get('zoneId')})")

        print("\n✓ Zone management example completed!")


if __name__ == "__main__":
    asyncio.run(zone_management_example())
