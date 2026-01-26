"""Device discovery example."""

import asyncio

from alnor_sdk import AlnorClient


async def main():
    """Discover devices on the network."""
    async with AlnorClient(timeout=3.0) as client:
        # List of potential device IP addresses
        hosts = [
            "192.168.1.100",
            "192.168.1.101",
            "192.168.1.102",
            "192.168.1.103",
        ]

        print(f"Scanning {len(hosts)} hosts for Alnor devices...")
        devices = await client.discover_devices(hosts)

        print(f"\nFound {len(devices)} device(s):")
        for device in devices:
            print(f"  - {device.device_id} at {device.host}")
            print(f"    Type: {device.product_type}")

            # Try to read state
            try:
                state = await client.get_state(device.device_id)
                print(f"    Speed: {state.speed}%")
            except Exception as e:
                print(f"    Error reading state: {e}")


if __name__ == "__main__":
    asyncio.run(main())
