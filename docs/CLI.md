# Alnor SDK CLI Usage Guide

The Alnor SDK includes a powerful command-line interface (CLI) for controlling and monitoring your Alnor ventilation devices from the terminal.

## Installation

Install the CLI with the SDK:

```bash
# Install SDK with CLI support
pip install alnor-sdk[cli]

# Or install from source
cd alnor-sdk
pip install -e ".[cli]"

# Optional: Install with TUI support (coming soon)
pip install alnor-sdk[cli,tui]
```

## Quick Start

```bash
# View available commands
alnor --help

# Connect to a device
alnor device connect 192.168.1.100 living_room --type HRU

# Check device status
alnor device status living_room

# Control device speed
alnor control speed living_room 75

# Monitor device in real-time
alnor monitor living_room
```

## Command Structure

The CLI follows a hierarchical command structure:

```
alnor
├── device    # Device management
├── control   # Device control
├── zone      # Zone management
└── monitor   # Real-time monitoring
```

## Device Commands

### List Devices

List all configured devices:

```bash
alnor device list

# JSON output for scripting
alnor device list --json
```

### Connect to Device

Connect to a device and save configuration:

```bash
alnor device connect <host> <name> [--type TYPE]

# Examples
alnor device connect 192.168.1.100 living_room --type HRU
alnor device connect 192.168.1.101 bedroom --type ExhaustFan
alnor device connect 192.168.1.102 bathroom --type CO2Sensor
```

**Device Types:**
- `HRU` - Heat Recovery Unit (default)
- `ExhaustFan` - Exhaust Fan
- `CO2Sensor` - CO2 Sensor
- `HumiditySensor` - Humidity Sensor

### Device Status

Get current device status and readings:

```bash
alnor device status <device-id>

# Examples
alnor device status living_room
alnor device status living_room --json
alnor device status living_room --watch  # Live updates
```

**Output includes:**
- Current mode and speed
- Temperature readings (indoor, outdoor, exhaust, supply)
- Sensor data (CO2, humidity)
- Fan speeds
- Filter status

### Disconnect Device

Remove device configuration:

```bash
alnor device disconnect <device-id>

# Example
alnor device disconnect living_room
```

### Rename Device

Rename a configured device:

```bash
alnor device rename <device-id> <new-name>

# Example
alnor device rename old_name new_name
```

## Control Commands

### Set Speed

Set device ventilation speed (0-100%):

```bash
alnor control speed <device-id> <speed>

# Examples
alnor control speed living_room 75
alnor control speed bedroom 50
alnor control speed bathroom 100
```

### Set Mode

Set device ventilation mode:

```bash
alnor control mode <device-id> <mode>

# Examples
alnor control mode living_room auto
alnor control mode bedroom away
alnor control mode bathroom party
```

**Available Modes:**
- `standby` - Minimal ventilation
- `away` - Low ventilation when away
- `home` - Normal home ventilation
- `home+` - Enhanced home ventilation
- `auto` - Automatic mode based on sensors
- `party` - Maximum ventilation

### Read Temperature

Read temperature from specific sensor:

```bash
alnor control temperature <device-id> [--sensor SENSOR]

# Examples
alnor control temperature living_room --sensor indoor
alnor control temperature living_room --sensor outdoor
alnor control temperature living_room --sensor exhaust
alnor control temperature living_room --sensor supply

# JSON output
alnor control temperature living_room --sensor indoor --json
```

## Zone Commands

Zones allow you to group devices and control them together.

### List Zones

List all configured zones:

```bash
alnor zone list

# JSON output
alnor zone list --json
```

### Create Zone

Create a new zone:

```bash
alnor zone create <zone-name>

# Example
alnor zone create upstairs
alnor zone create downstairs
```

### Add Device to Zone

Add a device to a zone:

```bash
alnor zone add <zone-id> <device-id>

# Example
alnor zone add upstairs living_room
alnor zone add upstairs bedroom
```

### Remove Device from Zone

Remove a device from a zone:

```bash
alnor zone remove <zone-id> <device-id>

# Example
alnor zone remove upstairs bedroom
```

### Control Zone

Set speed for all devices in a zone:

```bash
alnor zone control <zone-id> <speed>

# Example
alnor zone control upstairs 75
```

This sets the speed to 75% for all devices in the "upstairs" zone.

### Zone Status

Show zone information and devices:

```bash
alnor zone status <zone-id>

# Example
alnor zone status upstairs
```

### Delete Zone

Delete a zone:

```bash
alnor zone delete <zone-id>

# Skip confirmation
alnor zone delete <zone-id> --force
```

### Rename Zone

Rename a zone:

```bash
alnor zone rename <zone-id> <new-name>

# Example
alnor zone rename old_zone new_zone
```

## Monitor Command

Monitor device in real-time with live updates:

```bash
alnor monitor <device-id> [--interval SECONDS]

# Examples
alnor monitor living_room
alnor monitor living_room --interval 10
```

**Features:**
- Live updating display
- Speed bar visualization
- All sensor readings
- Temperature data
- Filter status
- Press Ctrl+C to stop

## Output Formats

The CLI supports multiple output formats:

### Terminal Output (Default)

Beautiful formatted output with colors and tables when running in a terminal.

### JSON Output

Machine-readable JSON format for scripting:

```bash
alnor device list --json
alnor device status living_room --json
alnor zone list --json
```

### Simple Text Output

Plain text output when piping to other commands:

```bash
alnor device list | grep living_room
alnor device status bedroom | grep Speed
```

## Configuration

Configuration is stored in:
- Linux/macOS: `~/.config/alnor/config.json`
- Windows: `%APPDATA%\alnor\config.json`

### Configuration Structure

```json
{
  "connection": {
    "type": "cloud",
    "timeout": 10.0
  },
  "cloud": {
    "username": "",
    "api_url": "https://api.connect2myhome.eu/v1"
  },
  "modbus": {
    "port": 502,
    "timeout": 5.0
  },
  "output": {
    "format": "auto",
    "color": true,
    "watch_interval": 5
  },
  "devices": {
    "living_room": {
      "host": "192.168.1.100",
      "type": "HRU",
      "name": "living_room"
    }
  },
  "zones": {
    "upstairs": {
      "name": "upstairs",
      "devices": ["living_room", "bedroom"]
    }
  }
}
```

## Example Workflows

### First-time Setup

```bash
# 1. Connect to your devices
alnor device connect 192.168.1.100 living_room --type HRU
alnor device connect 192.168.1.101 bedroom --type ExhaustFan

# 2. Check status
alnor device status living_room

# 3. Control device
alnor control speed living_room 50
alnor control mode living_room auto
```

### Zone Management

```bash
# 1. Create zones
alnor zone create upstairs
alnor zone create downstairs

# 2. Add devices to zones
alnor zone add upstairs living_room
alnor zone add upstairs bedroom
alnor zone add downstairs kitchen

# 3. Control entire zone
alnor zone control upstairs 70
```

### Monitoring

```bash
# Monitor a single device
alnor monitor living_room

# Monitor with custom interval
alnor monitor living_room --interval 10
```

### Scripting

```bash
# Get device speed in script
SPEED=$(alnor device status living_room --json | jq -r '.speed')
echo "Current speed: $SPEED%"

# Check if speed is too high
if [ $SPEED -gt 80 ]; then
    alnor control speed living_room 50
fi

# Control multiple devices
for device in living_room bedroom kitchen; do
    alnor control speed $device 60
done

# List all devices and filter
alnor device list --json | jq -r '.[].device_id'
```

### Daily Automation

```bash
#!/bin/bash
# Morning routine
alnor zone control upstairs 60

# Evening routine
alnor zone control downstairs 40

# Night routine
alnor zone control upstairs 30
```

## Global Options

Available on all commands:

- `--help`, `-h` - Show help message
- `--version`, `-v` - Show version
- `--json` - Output in JSON format (where applicable)

## Tips

1. **Use tab completion**: The CLI supports shell completion for Bash, Zsh, and Fish.

2. **JSON output for scripts**: Always use `--json` when scripting to get machine-readable output.

3. **Watch mode**: Use `--watch` flag on status commands for live monitoring without the full monitor interface.

4. **Zone for efficiency**: Group devices into zones to control multiple devices at once.

5. **Configuration persistence**: Devices and zones are saved automatically, so you only need to configure them once.

## Troubleshooting

### Device Not Found

```
Error: Device 'living_room' not found. Use 'alnor device connect' first.
```

**Solution**: Connect to the device first using `alnor device connect`.

### Connection Failed

```
Error: Failed to get device status: Connection refused
```

**Solution**:
- Check device IP address
- Ensure device is powered on and connected to network
- Verify network connectivity

### Speed Out of Range

```
Error: Speed must be between 0 and 100
```

**Solution**: Use a speed value between 0 and 100.

### Zone Already Exists

```
Error: Zone 'upstairs' already exists
```

**Solution**: Use a different zone name or delete the existing zone first.

## Future Features

Coming soon:
- Interactive TUI (Terminal User Interface)
- Device discovery on local network
- Cloud API integration
- Historical data visualization
- Scheduling and automation
- Configuration import/export

## Support

For issues and feature requests, please visit:
https://github.com/yourusername/alnor-sdk/issues
