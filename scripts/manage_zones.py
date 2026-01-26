"""Manage zones through cloud API."""

import asyncio
import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent / "src"))

from alnor_sdk.communication.cloud_client import CloudClient

async def manage_zones(username, password, action, *args):
    """Manage zones on the bridge."""
    async with CloudClient(username, password) as client:
        # Get bridge
        bridges = await client.get_bridges()
        if not bridges:
            print("No bridges found!")
            return

        bridge_id = bridges[0]["bridgeId"]
        bridge_name = bridges[0].get("name", "Unnamed")

        print(f"Bridge: {bridge_name}")
        print(f"Bridge ID: {bridge_id[:40]}...")
        print()

        if action == "list":
            # List all zones
            zones = await client.list_zones(bridge_id)
            if zones:
                print(f"Found {len(zones)} zones:")
                for zone in zones:
                    zone_id = zone.get("zoneId", "?")
                    zone_name = zone.get("name", "Unnamed")
                    print(f"  - {zone_name} (ID: {zone_id})")

                    # Show devices in this zone
                    devices = await client.get_devices(bridge_id)
                    zone_devices = [d for d in devices if d.get("zoneId") == zone_id]
                    if zone_devices:
                        for device in zone_devices:
                            print(f"    └─ {device.get('name', 'Unnamed device')}")
            else:
                print("No zones found (or only default zone)")

        elif action == "create":
            if len(args) < 1:
                print("Error: Please provide zone name")
                print("Usage: python manage_zones.py create 'Living Room'")
                return

            zone_name = args[0]
            print(f"Creating zone '{zone_name}'...")
            result = await client.create_zone(bridge_id, zone_name)
            zone_id = result.get("zoneId", "?")
            print(f"✓ Zone created with ID: {zone_id}")

        elif action == "rename":
            if len(args) < 2:
                print("Error: Please provide zone ID and new name")
                print("Usage: python manage_zones.py rename <zone_id> 'New Name'")
                return

            zone_id = args[0]
            new_name = args[1]
            print(f"Renaming zone {zone_id} to '{new_name}'...")
            result = await client.update_zone(bridge_id, zone_id, new_name)
            print(f"✓ Zone renamed to: {result.get('name', new_name)}")

        elif action == "delete":
            if len(args) < 1:
                print("Error: Please provide zone ID")
                print("Usage: python manage_zones.py delete <zone_id>")
                return

            zone_id = args[0]
            print(f"Deleting zone {zone_id}...")
            await client.delete_zone(bridge_id, zone_id)
            print("✓ Zone deleted")

        elif action == "assign":
            if len(args) < 2:
                print("Error: Please provide device name/ID and zone name/ID")
                print("Usage: python manage_zones.py assign <device_name_or_id> <zone_name_or_id>")
                return

            device_identifier = args[0]
            zone_identifier = args[1]

            # Get all devices and zones
            devices = await client.get_devices(bridge_id)
            zones = await client.list_zones(bridge_id)

            # Find device by name or ID
            device = None
            for d in devices:
                if d["deviceId"] == device_identifier or d.get("name", "").lower() == device_identifier.lower():
                    device = d
                    break

            if not device:
                print(f"❌ Device '{device_identifier}' not found")
                print("\nAvailable devices:")
                for d in devices:
                    print(f"  - {d.get('name', 'Unnamed')} (ID: {d['deviceId'][:40]}...)")
                return

            device_id = device["deviceId"]
            device_name = device.get("name", "Unnamed")

            # Find zone by name or ID
            zone = None
            for z in zones:
                if z.get("zoneId") == zone_identifier or z.get("name", "").lower() == zone_identifier.lower():
                    zone = z
                    break

            if not zone:
                print(f"❌ Zone '{zone_identifier}' not found")
                print("\nAvailable zones:")
                for z in zones:
                    print(f"  - {z.get('name', 'Unnamed')} (ID: {z.get('zoneId')})")
                return

            zone_id = zone.get("zoneId")
            zone_name = zone.get("name", "Unnamed")

            print(f"Assigning device '{device_name}' to zone '{zone_name}'...")
            result = await client.set_device_zone(device_id, zone_id)
            print(f"✓ Device assigned to zone: {zone_name}")

        elif action == "devices":
            # List all devices and their zones
            devices = await client.get_devices(bridge_id)
            zones = await client.list_zones(bridge_id)

            # Create zone name lookup
            zone_names = {z.get("zoneId"): z.get("name", "Unnamed") for z in zones}
            zone_names["default"] = "Default Zone"

            print("Devices and their zones:")
            for device in devices:
                device_id = device["deviceId"]
                device_name = device.get("name", "Unnamed")
                zone_id = device.get("zoneId", "default")
                zone_name = zone_names.get(zone_id, zone_id)
                print(f"  - {device_name}")
                print(f"    Zone: {zone_name} ({zone_id})")
                print(f"    Device ID: {device_id[:40]}...")

        else:
            print(f"Unknown action: {action}")
            print_usage()

def print_usage():
    print("\nUsage:")
    print("  python manage_zones.py list                                 - List all zones")
    print("  python manage_zones.py devices                              - List devices and their zones")
    print("  python manage_zones.py create 'Living Room'                 - Create new zone")
    print("  python manage_zones.py rename <zone_id> 'New Name'          - Rename zone")
    print("  python manage_zones.py delete <zone_id>                     - Delete zone")
    print("  python manage_zones.py assign <device_name> <zone_name>     - Assign device to zone (by name or ID)")
    print("\nExamples:")
    print("  python manage_zones.py list")
    print("  python manage_zones.py create 'Bedroom'")
    print("  python manage_zones.py assign MVHR Landing                  # By name")
    print("  python manage_zones.py assign f47e4f146c6a... abc123        # By ID")

if __name__ == "__main__":
    import os

    if len(sys.argv) < 2:
        print("Zone Management Tool")
        print("=" * 50)
        print_usage()
        sys.exit(1)

    username = os.getenv("ALNOR_CLOUD_USERNAME")
    password = os.getenv("ALNOR_CLOUD_PASSWORD")

    if not username or not password:
        print("Error: ALNOR_CLOUD_USERNAME and ALNOR_CLOUD_PASSWORD environment variables must be set")
        sys.exit(1)

    action = sys.argv[1]
    args = sys.argv[2:] if len(sys.argv) > 2 else []

    asyncio.run(manage_zones(username, password, action, *args))
