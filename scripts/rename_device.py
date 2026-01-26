"""Rename device through cloud API."""

import asyncio
import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent / "src"))

from alnor_sdk.communication.cloud_client import CloudClient

async def rename_device(username, password, new_name):
    """Rename the device."""
    async with CloudClient(username, password) as client:
        # Get bridge and devices
        bridges = await client.get_bridges()
        if not bridges:
            print("No bridges found!")
            return
        
        bridge_id = bridges[0]["bridgeId"]
        devices = await client.get_devices(bridge_id)
        
        if not devices:
            print("No devices found!")
            return
        
        device = devices[0]
        device_id = device["deviceId"]
        current_name = device.get("name", "Unnamed")
        
        print(f"Current device name: {current_name}")
        print(f"Device ID: {device_id[:40]}...")
        
        # Rename device
        print(f"\nRenaming device to '{new_name}'...")
        result = await client.update_device_name(device_id, new_name)
        print(f"✓ Device renamed to: {result['name']}")

if __name__ == "__main__":
    import os

    if len(sys.argv) < 2:
        print("Usage: python rename_device.py 'New Device Name'")
        print("\nExample:")
        print("  python rename_device.py 'HRQ PremAir 450'")
        print("  python rename_device.py 'Living Room MVHR'")
        sys.exit(1)

    username = os.getenv("ALNOR_CLOUD_USERNAME")
    password = os.getenv("ALNOR_CLOUD_PASSWORD")

    if not username or not password:
        print("Error: ALNOR_CLOUD_USERNAME and ALNOR_CLOUD_PASSWORD environment variables must be set")
        sys.exit(1)

    new_name = sys.argv[1]

    asyncio.run(rename_device(username, password, new_name))
