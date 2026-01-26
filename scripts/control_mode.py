"""Control ventilation mode through cloud API."""

import asyncio
import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent / "src"))

from alnor_sdk.communication.cloud_client import CloudClient
from alnor_sdk.controllers.cloud_heat_recovery_controller import CloudHeatRecoveryController
from alnor_sdk.models.enums import VentilationMode

async def control_mode(username, password, mode_name=None):
    """Show current mode or set new mode."""
    async with CloudClient(username, password) as client:
        # Get bridge and device
        bridges = await client.get_bridges()
        bridge_id = bridges[0]["bridgeId"]
        devices = await client.get_devices(bridge_id)
        device_id = devices[0]["deviceId"]
        device_name = devices[0].get("name", "Device")
        
        # Create controller
        controller = CloudHeatRecoveryController(client, device_id)
        
        # Get current state
        state = await controller.get_state()
        current_mode = state.mode.value if hasattr(state.mode, 'value') else str(state.mode)
        
        print(f"Device: {device_name}")
        print(f"Current Mode: {current_mode.upper()}")
        print(f"Current Speed: {state.speed}%")
        
        if mode_name:
            # Set new mode
            mode_map = {
                "standby": VentilationMode.STANDBY,
                "away": VentilationMode.AWAY,
                "home": VentilationMode.HOME,
                "home+": VentilationMode.HOME_PLUS,
                "homeplus": VentilationMode.HOME_PLUS,
                "auto": VentilationMode.AUTO,
                "party": VentilationMode.PARTY,
            }

            if mode_name.lower() not in mode_map:
                print(f"\n❌ Invalid mode '{mode_name}'")
                print("\nAvailable modes:")
                for m in ["standby", "away", "home", "home+", "auto", "party"]:
                    print(f"  - {m}")
                sys.exit(1)
            
            new_mode = mode_map[mode_name.lower()]
            print(f"\nSetting mode to {mode_name.upper()}...")
            await controller.set_mode(new_mode)
            
            # Wait a moment and read again
            await asyncio.sleep(2)
            state = await controller.get_state()
            new_mode_display = state.mode.value if hasattr(state.mode, 'value') else str(state.mode)
            
            print(f"✓ Mode changed to: {new_mode_display.upper()}")
            print(f"✓ New speed: {state.speed}%")
        else:
            # Just show available modes
            print("\nAvailable modes:")
            print("  STANDBY  - Device off (0% speed)")
            print("  AWAY     - Low speed (minimal ventilation)")
            print("  HOME     - Normal speed (regular use)")
            print("  HOME+    - High speed (enhanced ventilation)")
            print("  AUTO     - Automatic (sensor-based)")
            print("  PARTY    - Maximum speed (maximum ventilation)")
            print("\nUsage:")
            print(f"  python control_mode.py [mode]")
            print(f"\nExamples:")
            print(f"  python control_mode.py standby")
            print(f"  python control_mode.py home")
            print(f"  python control_mode.py home+")
            print(f"  python control_mode.py auto")

if __name__ == "__main__":
    import os

    username = os.getenv("ALNOR_CLOUD_USERNAME")
    password = os.getenv("ALNOR_CLOUD_PASSWORD")

    if not username or not password:
        print("Error: ALNOR_CLOUD_USERNAME and ALNOR_CLOUD_PASSWORD environment variables must be set")
        sys.exit(1)

    mode_name = sys.argv[1] if len(sys.argv) > 1 else None

    asyncio.run(control_mode(username, password, mode_name))
