"""
Example: Using Alnor CLI programmatically from Python

This example shows how to call the CLI commands from Python code,
which can be useful for integration into other Python applications.
"""

import subprocess
import json
from typing import Dict, List, Any


class AlnorCLI:
    """Wrapper for Alnor CLI commands."""

    def __init__(self):
        """Initialize CLI wrapper."""
        # Check if alnor CLI is available
        try:
            result = subprocess.run(
                ["alnor", "--version"],
                capture_output=True,
                text=True,
                check=True,
            )
            print(f"Using {result.stdout.strip()}")
        except (subprocess.CalledProcessError, FileNotFoundError):
            raise RuntimeError(
                "Alnor CLI not found. Install with: pip install alnor-sdk[cli]"
            )

    def _run_command(self, args: List[str], json_output: bool = False) -> str:
        """Run CLI command and return output.

        Args:
            args: Command arguments
            json_output: Whether to request JSON output

        Returns:
            Command output as string
        """
        cmd = ["alnor"] + args
        if json_output and "--json" not in args:
            cmd.append("--json")

        result = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            check=True,
        )
        return result.stdout.strip()

    def list_devices(self) -> List[Dict[str, Any]]:
        """List all devices.

        Returns:
            List of device dictionaries
        """
        output = self._run_command(["device", "list"], json_output=True)
        return json.loads(output) if output else []

    def connect_device(
        self, host: str, device_id: str, device_type: str = "HRU"
    ) -> None:
        """Connect to a device.

        Args:
            host: Device IP address
            device_id: Device identifier
            device_type: Device type (HRU, ExhaustFan, etc.)
        """
        self._run_command(
            ["device", "connect", host, device_id, "--type", device_type]
        )

    def get_device_status(self, device_id: str) -> Dict[str, Any]:
        """Get device status.

        Args:
            device_id: Device identifier

        Returns:
            Device status dictionary
        """
        output = self._run_command(
            ["device", "status", device_id], json_output=True
        )
        return json.loads(output)

    def set_speed(self, device_id: str, speed: int) -> None:
        """Set device speed.

        Args:
            device_id: Device identifier
            speed: Speed percentage (0-100)
        """
        self._run_command(["control", "speed", device_id, str(speed)])

    def set_mode(self, device_id: str, mode: str) -> None:
        """Set device mode.

        Args:
            device_id: Device identifier
            mode: Ventilation mode
        """
        self._run_command(["control", "mode", device_id, mode])

    def create_zone(self, zone_id: str) -> None:
        """Create a zone.

        Args:
            zone_id: Zone identifier
        """
        self._run_command(["zone", "create", zone_id])

    def add_to_zone(self, zone_id: str, device_id: str) -> None:
        """Add device to zone.

        Args:
            zone_id: Zone identifier
            device_id: Device identifier
        """
        self._run_command(["zone", "add", zone_id, device_id])

    def control_zone(self, zone_id: str, speed: int) -> None:
        """Control all devices in zone.

        Args:
            zone_id: Zone identifier
            speed: Speed percentage (0-100)
        """
        self._run_command(["zone", "control", zone_id, str(speed)])

    def list_zones(self) -> List[Dict[str, Any]]:
        """List all zones.

        Returns:
            List of zone dictionaries
        """
        output = self._run_command(["zone", "list"], json_output=True)
        return json.loads(output) if output else []


def main():
    """Example usage of CLI wrapper."""
    cli = AlnorCLI()

    # Example 1: Connect to devices
    print("Example 1: Connecting to devices")
    try:
        cli.connect_device("192.168.1.100", "living_room", "HRU")
        print("✓ Connected to living room device")
    except subprocess.CalledProcessError as e:
        print(f"⚠ Could not connect: {e}")

    # Example 2: List devices
    print("\nExample 2: Listing devices")
    devices = cli.list_devices()
    print(f"Found {len(devices)} device(s)")
    for device in devices:
        print(f"  - {device['device_id']}: {device['name']} ({device['type']})")

    # Example 3: Get device status
    print("\nExample 3: Getting device status")
    try:
        status = cli.get_device_status("living_room")
        print(f"Device: {status.get('name', 'N/A')}")
        print(f"Speed: {status.get('speed', 0)}%")
        print(f"Mode: {status.get('mode', 'N/A')}")
    except subprocess.CalledProcessError as e:
        print(f"⚠ Could not get status: {e}")

    # Example 4: Control device
    print("\nExample 4: Controlling device")
    try:
        cli.set_speed("living_room", 75)
        print("✓ Set speed to 75%")

        cli.set_mode("living_room", "auto")
        print("✓ Set mode to AUTO")
    except subprocess.CalledProcessError as e:
        print(f"⚠ Could not control device: {e}")

    # Example 5: Zone management
    print("\nExample 5: Zone management")
    try:
        cli.create_zone("upstairs")
        print("✓ Created zone 'upstairs'")

        cli.add_to_zone("upstairs", "living_room")
        print("✓ Added living_room to upstairs zone")

        cli.control_zone("upstairs", 60)
        print("✓ Set upstairs zone speed to 60%")

        zones = cli.list_zones()
        print(f"Total zones: {len(zones)}")
    except subprocess.CalledProcessError as e:
        print(f"⚠ Zone operation failed: {e}")

    # Example 6: Automation logic
    print("\nExample 6: Automation logic")
    try:
        status = cli.get_device_status("living_room")
        current_speed = status.get("speed", 0)

        # Adjust speed based on time of day
        import datetime

        hour = datetime.datetime.now().hour

        if 22 <= hour or hour < 6:  # Night (10 PM - 6 AM)
            target_speed = 30
            target_mode = "away"
        elif 8 <= hour < 18:  # Day (8 AM - 6 PM)
            target_speed = 60
            target_mode = "auto"
        else:  # Morning/Evening
            target_speed = 50
            target_mode = "home"

        if current_speed != target_speed:
            cli.set_speed("living_room", target_speed)
            cli.set_mode("living_room", target_mode)
            print(f"✓ Adjusted speed to {target_speed}% (mode: {target_mode})")
        else:
            print(f"✓ Speed already optimal at {current_speed}%")

    except subprocess.CalledProcessError as e:
        print(f"⚠ Automation failed: {e}")


if __name__ == "__main__":
    main()
