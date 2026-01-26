"""Rename bridge (gateway) through cloud API."""

import asyncio
import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent / "src"))

from alnor_sdk.communication.cloud_client import CloudClient

async def rename_bridge(username, password, new_name):
    """Rename the bridge."""
    async with CloudClient(username, password) as client:
        # Get bridge
        bridges = await client.get_bridges()
        if not bridges:
            print("No bridges found!")
            return
        
        bridge = bridges[0]
        bridge_id = bridge["bridgeId"]
        current_name = bridge.get("name", "Unnamed")
        
        print(f"Current bridge name: {current_name}")
        print(f"Bridge ID: {bridge_id}")
        
        # Rename bridge
        print(f"\nRenaming bridge to '{new_name}'...")
        result = await client.update_bridge_name(bridge_id, new_name)
        print(f"✓ Bridge renamed to: {result['name']}")

if __name__ == "__main__":
    import os

    if len(sys.argv) < 2:
        print("Usage: python rename_bridge.py 'New Bridge Name'")
        print("\nExample:")
        print("  python rename_bridge.py 'Home Gateway'")
        print("  python rename_bridge.py 'Anthony\\'s Home'")
        sys.exit(1)

    username = os.getenv("ALNOR_CLOUD_USERNAME")
    password = os.getenv("ALNOR_CLOUD_PASSWORD")

    if not username or not password:
        print("Error: ALNOR_CLOUD_USERNAME and ALNOR_CLOUD_PASSWORD environment variables must be set")
        sys.exit(1)

    new_name = sys.argv[1]

    asyncio.run(rename_bridge(username, password, new_name))
