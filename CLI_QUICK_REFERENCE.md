# Alnor CLI Quick Reference

Quick reference card for the most common Alnor CLI commands.

## Installation

```bash
pip install alnor-sdk[cli]
```

## Device Management

| Command | Description |
|---------|-------------|
| `alnor device list` | List all configured devices |
| `alnor device list --json` | List devices in JSON format |
| `alnor device connect <host> <name> --type <TYPE>` | Connect to a device |
| `alnor device status <device-id>` | Show device status |
| `alnor device status <device-id> --json` | Get status as JSON |
| `alnor device status <device-id> --watch` | Watch status (live updates) |
| `alnor device disconnect <device-id>` | Remove device |
| `alnor device rename <old-id> <new-name>` | Rename device |

### Device Types

- `HRU` - Heat Recovery Unit (default)
- `ExhaustFan` - Exhaust Fan
- `CO2Sensor` - CO2 Sensor
- `HumiditySensor` - Humidity Sensor

## Device Control

| Command | Description |
|---------|-------------|
| `alnor control speed <device-id> <0-100>` | Set ventilation speed |
| `alnor control mode <device-id> <mode>` | Set ventilation mode |
| `alnor control temperature <device-id> --sensor <type>` | Read temperature |

### Ventilation Modes

- `standby` - Minimal ventilation
- `away` - Low ventilation when away
- `home` - Normal home ventilation
- `home+` - Enhanced home ventilation
- `auto` - Automatic based on sensors
- `party` - Maximum ventilation

### Temperature Sensors

- `indoor` - Indoor temperature
- `outdoor` - Outdoor temperature
- `exhaust` - Exhaust air temperature
- `supply` - Supply air temperature

## Zone Management

| Command | Description |
|---------|-------------|
| `alnor zone list` | List all zones |
| `alnor zone create <name>` | Create new zone |
| `alnor zone add <zone-id> <device-id>` | Add device to zone |
| `alnor zone remove <zone-id> <device-id>` | Remove device from zone |
| `alnor zone control <zone-id> <speed>` | Control all devices in zone |
| `alnor zone status <zone-id>` | Show zone status |
| `alnor zone delete <zone-id>` | Delete zone |
| `alnor zone rename <old-id> <new-name>` | Rename zone |

## Monitoring

| Command | Description |
|---------|-------------|
| `alnor monitor <device-id>` | Real-time monitoring (default 5s) |
| `alnor monitor <device-id> --interval 10` | Monitor with custom interval |

Press `Ctrl+C` to stop monitoring.

## Global Options

| Option | Description |
|--------|-------------|
| `--help` | Show help message |
| `--version` | Show version |
| `--json` | Output as JSON (where applicable) |

## Common Workflows

### First-time Setup

```bash
# 1. Connect to devices
alnor device connect 192.168.1.100 living_room --type HRU
alnor device connect 192.168.1.101 bedroom --type ExhaustFan

# 2. Check status
alnor device list

# 3. Control a device
alnor control speed living_room 60
```

### Zone Control

```bash
# 1. Create zone
alnor zone create upstairs

# 2. Add devices
alnor zone add upstairs living_room
alnor zone add upstairs bedroom

# 3. Control zone
alnor zone control upstairs 70
```

### Automation Script

```bash
#!/bin/bash
# Morning routine
alnor control speed living_room 60
alnor control mode living_room auto

# Evening routine
alnor control speed living_room 40
alnor control mode living_room away
```

### Scripting with JSON

```bash
# Get speed in script
SPEED=$(alnor device status living_room --json | jq -r '.speed')

# Check if speed is too high
if [ $SPEED -gt 80 ]; then
    alnor control speed living_room 50
fi
```

## Configuration

Config file location:
- Linux/macOS: `~/.config/alnor/config.json`
- Windows: `%APPDATA%\alnor\config.json`

Configuration is saved automatically when you connect devices or create zones.

## Examples

### Connect and Control

```bash
# Connect
alnor device connect 192.168.1.100 living_room --type HRU

# Set speed
alnor control speed living_room 75

# Set mode
alnor control mode living_room auto

# Check status
alnor device status living_room
```

### Zone Setup and Control

```bash
# Create zones
alnor zone create upstairs
alnor zone create downstairs

# Add devices
alnor zone add upstairs living_room
alnor zone add upstairs bedroom
alnor zone add downstairs kitchen

# Control zones
alnor zone control upstairs 60
alnor zone control downstairs 40

# List zones
alnor zone list
```

### Monitoring

```bash
# Monitor device
alnor monitor living_room

# Monitor with custom interval
alnor monitor living_room --interval 10

# Monitor in watch mode
alnor device status living_room --watch
```

### JSON Output for Scripting

```bash
# List all devices
alnor device list --json

# Get device status
alnor device status living_room --json

# Parse with jq
alnor device status living_room --json | jq '.speed'
alnor device status living_room --json | jq '.indoor_temp'

# List zones
alnor zone list --json

# Get temperature
alnor control temperature living_room --sensor indoor --json
```

## Tips

1. **Use `--json` for scripts**: Always use JSON output when scripting for reliable parsing
2. **Tab completion**: Install shell completion with `alnor --install-completion`
3. **Help is everywhere**: Use `--help` on any command for detailed information
4. **Zones save time**: Group related devices into zones for easier control
5. **Monitor for debugging**: Use `alnor monitor` to see live device data
6. **Pipe friendly**: CLI automatically outputs simple text when piped

## Troubleshooting

| Issue | Solution |
|-------|----------|
| "Device not found" | Use `alnor device connect` first |
| "Connection refused" | Check device IP and network |
| "Speed must be 0-100" | Use valid speed range |
| "Zone already exists" | Choose different zone name or delete existing |
| Monitor not working | Not supported in pipes, use terminal |

## Documentation

- Full CLI Guide: `docs/CLI.md`
- SDK Documentation: `README.md`
- Examples: `examples/cli_automation.sh`, `examples/cli_programmatic.py`

## Support

For issues and questions:
- GitHub Issues: https://github.com/yourusername/alnor-sdk/issues
- Documentation: https://github.com/yourusername/alnor-sdk
