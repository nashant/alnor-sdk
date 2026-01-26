"""Example: Control Alnor device via cloud API.

This example demonstrates how to use the cloud API to control an Alnor
ventilation device through the internet gateway.

Requirements:
    - Valid Alnor cloud account (from mobile app)
    - Device registered and connected to gateway
    - Gateway connected to internet

Usage:
    # Option 1: Use environment variables (recommended)
    # Set ALNOR_CLOUD_USERNAME and ALNOR_CLOUD_PASSWORD environment variables
    python examples/cloud_control.py

    # Option 2: Pass credentials as command-line arguments
    python examples/cloud_control.py USERNAME PASSWORD
"""

import asyncio
import sys
from pathlib import Path

# Add src to path for development
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from alnor_sdk.communication import AlnorCloudApi, CloudClient
from alnor_sdk.controllers import HeatRecoveryUnitController
from alnor_sdk.models.enums import VentilationMode
from alnor_sdk.exceptions import CloudAuthenticationError, ConnectionError


async def main():
    """Main example function."""
    # Support both command-line arguments and environment variables
    if len(sys.argv) >= 3:
        # Command-line arguments provided
        username = sys.argv[1]
        password = sys.argv[2]
        print("Using credentials from command-line arguments")
    else:
        # Try to load from environment variables
        print("Using credentials from environment variables")
        print("(Set ALNOR_CLOUD_USERNAME and ALNOR_CLOUD_PASSWORD)")
        username = None
        password = None

    print("=" * 60)
    print("  Alnor Cloud API Example")
    print("=" * 60)

    # Create cloud API client
    api = AlnorCloudApi(username, password, timeout=10.0)

    try:
        # Connect and authenticate
        print(f"\nAuthenticating as '{api.username}'...")
        async with api:
            print(f"✓ Authentication successful!")
            print(f"  Session ID: {api.session_id[:20]}...")

            # Get bridges (gateways)
            print("\nFetching bridges...")
            bridges = await api.get_bridges()
            print(f"✓ Found {len(bridges)} bridge(s)")

            if not bridges:
                print("\n⚠  No bridges found. Is your gateway online?")
                return

            # Display bridges
            for i, bridge in enumerate(bridges, 1):
                bridge_id = bridge.get("bridgeId", "unknown")
                name = bridge.get("name", "Unnamed")
                status = bridge.get("status", "unknown")
                print(f"  {i}. {name} (ID: {bridge_id}, Status: {status})")

            # Get devices for first bridge
            bridge = bridges[0]
            bridge_id = bridge.get("bridgeId")
            print(f"\nFetching devices for bridge '{bridge.get('name')}'...")
            devices = await api.get_devices(bridge_id)
            print(f"✓ Found {len(devices)} device(s)")

            if not devices:
                print("\n⚠  No devices found. Is your MVHR unit connected?")
                return

            # Display devices
            for i, device in enumerate(devices, 1):
                device_id = device.get("deviceId", "unknown")
                name = device.get("name", "Unnamed")
                product_id = device.get("productId", "unknown")
                zone_name = device.get("zoneName", "No zone")
                print(f"  {i}. {name}")
                print(f"     ID: {device_id}")
                print(f"     Product: {product_id}")
                print(f"     Zone: {zone_name}")

            # Control first device
            device = devices[0]
            device_id = device.get("deviceId")
            device_name = device.get("name", "Device")

            print(f"\n{'=' * 60}")
            print(f"  Controlling Device: {device_name}")
            print(f"{'=' * 60}")

            # Create register-based client and controller
            # CloudClient wraps the API and works identically to ModbusClient
            product_id = device.get("productId", "0001c89f")  # Default to common HRU
            client = CloudClient(api, device_id)
            controller = HeatRecoveryUnitController(client, device_id, product_id)

            # Read current state
            print("\nReading current device state...")
            state = await controller.get_state()
            print(f"✓ Current state:")
            mode_display = state.mode.value if hasattr(state.mode, "value") else str(state.mode)
            print(f"  Mode: {mode_display.upper()}")
            print(f"  Speed: {state.speed}%")
            print(f"  Exhaust fan: {state.exhaust_fan_speed}%")
            print(f"  Supply fan: {state.supply_fan_speed}%")

            if state.indoor_temperature:
                print(f"  Indoor temp: {state.indoor_temperature:.1f}°C")
            if state.outdoor_temperature:
                print(f"  Outdoor temp: {state.outdoor_temperature:.1f}°C")
            if state.exhaust_temperature:
                print(f"  Exhaust temp: {state.exhaust_temperature:.1f}°C")
            if state.supply_temperature:
                print(f"  Supply temp: {state.supply_temperature:.1f}°C")

            if state.filter_days_remaining:
                print(f"  Filter: {state.filter_days_remaining} days remaining")

            if state.fault_status:
                print(f"  ⚠  Fault: Status={state.fault_status}, Code={state.fault_code}")

            # Example: Set to HOME mode
            print(f"\nSetting ventilation mode to HOME...")
            await controller.set_mode(VentilationMode.HOME)
            print(f"✓ Mode changed successfully")

            # Wait a moment
            await asyncio.sleep(2)

            # Read state again to confirm
            print(f"\nReading state after change...")
            state = await controller.get_state()
            print(f"✓ New state:")
            mode_display = state.mode.value if hasattr(state.mode, "value") else str(state.mode)
            print(f"  Mode: {mode_display.upper()}")
            print(f"  Speed: {state.speed}%")

            # Example: Get specific temperature
            print(f"\nReading indoor temperature...")
            indoor_temp = await controller.get_temperature("indoor")
            print(f"✓ Indoor temperature: {indoor_temp:.1f}°C")

            # Example: Get filter status
            print(f"\nChecking filter status...")
            filter_days = await controller.get_filter_status()
            print(f"✓ Filter: {filter_days} days remaining")
            if filter_days < 30:
                print(f"  ⚠  Filter replacement recommended soon")

            print(f"\n{'=' * 60}")
            print(f"  Success! Cloud API is working.")
            print(f"{'=' * 60}")

    except CloudAuthenticationError as e:
        print(f"\n✗ Authentication failed: {e}")
        print(f"\nPossible solutions:")
        print(f"  1. Verify credentials in the Alnor mobile app")
        print(f"  2. Check for verification emails from Alnor/connect2myhome.eu")
        print(f"  3. Try resetting your password in the app")
        sys.exit(1)

    except ConnectionError as e:
        print(f"\n✗ Connection error: {e}")
        print(f"\nCheck:")
        print(f"  1. Your internet connection")
        print(f"  2. That your gateway is online")
        print(f"  3. That your device is connected to the gateway")
        sys.exit(1)

    except Exception as e:
        print(f"\n✗ Unexpected error: {e}")
        import traceback

        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    asyncio.run(main())
