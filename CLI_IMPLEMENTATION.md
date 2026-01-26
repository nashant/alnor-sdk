# CLI Implementation Summary

This document provides a comprehensive overview of the Alnor SDK CLI implementation.

## Overview

The Alnor SDK CLI is a powerful command-line interface built with Typer and Rich that allows users to control and monitor Alnor ventilation devices directly from the terminal. The CLI provides an intuitive, user-friendly way to interact with devices without writing Python code.

## Architecture

### Technology Stack

- **Typer**: Modern CLI framework with automatic help generation and type hints
- **Rich**: Beautiful terminal formatting with tables, colors, and progress bars
- **Shellingham**: Shell detection for completion support
- **Python 3.13+**: Modern Python with async/await support

### Directory Structure

```
src/alnor_sdk/cli/
├── __init__.py              # Package initialization
├── __main__.py              # CLI entry point
├── app.py                   # Main Typer application
├── utils.py                 # Utility functions (console, errors)
├── config.py                # Configuration file management
├── config.example.json      # Example configuration
├── commands/                # Command modules
│   ├── __init__.py
│   ├── device.py           # Device management commands
│   ├── control.py          # Device control commands
│   ├── zone.py             # Zone management commands
│   └── monitor.py          # Real-time monitoring
├── formatters/              # Output formatters
│   ├── __init__.py
│   ├── table.py            # Rich table formatter
│   ├── json_formatter.py   # JSON output formatter
│   └── simple.py           # Plain text formatter
└── tui/                     # Future: Terminal UI (optional)
    └── __init__.py
```

## Features Implemented

### Phase 1: Core Infrastructure ✓

- **Entry Point**: `alnor` command available after installation
- **Configuration Management**: JSON-based config at `~/.config/alnor/config.json`
- **Smart Output Detection**: Automatically detects terminal vs pipe for formatting
- **Multiple Output Formatters**:
  - Table formatter (Rich tables) for terminals
  - JSON formatter for scripting
  - Simple text formatter for pipes

### Phase 2: Device Commands ✓

```bash
alnor device list [--json]
alnor device connect <host> <name> [--type TYPE]
alnor device disconnect <device-id>
alnor device status <device-id> [--json] [--watch]
alnor device rename <old-id> <new-name>
```

**Features:**
- List all configured devices
- Connect to devices and save configuration
- View detailed device status with sensor readings
- Watch mode for live status updates
- Rename devices

### Phase 3: Control Commands ✓

```bash
alnor control speed <device-id> <0-100>
alnor control mode <device-id> <standby|away|home|home+|auto|party>
alnor control temperature <device-id> [--sensor TYPE] [--json]
```

**Features:**
- Set ventilation speed (0-100%)
- Change ventilation mode
- Read temperature sensors (indoor, outdoor, exhaust, supply)
- JSON output for all commands

### Phase 4: Zone Commands ✓

```bash
alnor zone list [--json]
alnor zone create <name>
alnor zone delete <zone-id> [--force]
alnor zone rename <old-id> <new-name>
alnor zone add <zone-id> <device-id>
alnor zone remove <zone-id> <device-id>
alnor zone control <zone-id> <speed>
alnor zone status <zone-id> [--json]
```

**Features:**
- Create and manage zones
- Add/remove devices from zones
- Control all devices in a zone simultaneously
- View zone status and device list

### Phase 5: Monitor Command ✓

```bash
alnor monitor <device-id> [--interval SECONDS]
```

**Features:**
- Real-time live monitoring with Rich Live display
- Visual speed bar
- All sensor readings
- Temperature data
- Filter status
- Auto-refresh at configurable intervals
- Graceful Ctrl+C handling

## Configuration System

### Configuration File

Location:
- Linux/macOS: `~/.config/alnor/config.json`
- Windows: `%APPDATA%\alnor\config.json`

Structure:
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

### Config Management

- **Automatic creation**: Config file created on first use
- **Persistence**: Device and zone configurations saved automatically
- **Type-safe access**: `get()` and `set()` methods with dot notation
- **Default values**: Sensible defaults for all settings

## Output Formats

### 1. Terminal Output (Default)

Rich-formatted output with:
- Colored text
- Beautiful tables
- Progress bars
- Panels with borders
- Icons and emojis

### 2. JSON Output

Machine-readable JSON for scripting:
```bash
alnor device list --json
alnor device status living_room --json | jq '.speed'
```

### 3. Simple Text Output

Plain text when piping to other commands:
```bash
alnor device list | grep living
alnor device status bedroom | grep Speed
```

## Error Handling

- **User-friendly messages**: Clear error messages with suggestions
- **Exit codes**: Proper exit codes for scripting
- **Validation**: Input validation with helpful feedback
- **Graceful degradation**: Falls back to simple output when Rich unavailable

## Integration with SDK

The CLI uses the core SDK's async API:
- `AlnorClient` for device connections
- `DeviceType` enum for device types
- `VentilationMode` enum for modes
- All async operations wrapped in `asyncio.run()`

## Examples

### Example 1: Shell Automation

`examples/cli_automation.sh`:
- Morning, evening, and night routines
- Status checking
- Zone control
- Cron job examples

### Example 2: Python Integration

`examples/cli_programmatic.py`:
- `AlnorCLI` wrapper class
- Calling CLI from Python code
- JSON parsing for automation
- Time-based automation logic

## Documentation

### User Documentation

`docs/CLI.md`:
- Complete command reference
- Installation instructions
- Quick start guide
- Example workflows
- Troubleshooting guide
- Scripting examples

### Developer Documentation

This file (`CLI_IMPLEMENTATION.md`):
- Architecture overview
- Implementation details
- File structure
- Extension guide

## Installation

### End Users

```bash
# CLI only
pip install alnor-sdk[cli]

# With TUI (future)
pip install alnor-sdk[cli,tui]
```

### Developers

```bash
# Development installation
git clone https://github.com/yourusername/alnor-sdk
cd alnor-sdk
pip install -e ".[cli,dev]"

# Test CLI
alnor --help
```

## Testing

### Manual Testing

```bash
# Test help
alnor --help
alnor device --help
alnor control --help

# Test version
alnor --version

# Test device list (no devices)
alnor device list
alnor device list --json

# Test zone list (no zones)
alnor zone list
alnor zone list --json
```

### Integration Testing

Test with real devices:
```bash
# Connect device
alnor device connect 192.168.1.100 test_device --type HRU

# Get status
alnor device status test_device

# Control device
alnor control speed test_device 75
alnor control mode test_device auto

# Monitor
alnor monitor test_device --interval 5
```

## Future Enhancements

### Phase 6: Interactive TUI (Optional)

Using Textual framework:
- Full-screen terminal application
- Keyboard navigation
- Real-time dashboard
- Multiple device views
- Historical data graphs

### Additional Features

1. **Device Discovery**: Auto-discover devices on local network
2. **Cloud Integration**: Direct cloud API commands
3. **Scheduling**: Built-in scheduling system
4. **Automation**: Rule-based automation engine
5. **Export/Import**: Configuration export/import
6. **History**: Historical data logging and viewing
7. **Notifications**: Alert system for device issues
8. **Plugins**: Plugin system for extensions

## Performance Considerations

- **Async operations**: All device operations use async/await
- **Caching**: Configuration cached in memory
- **Lazy loading**: Commands loaded on-demand
- **Fast startup**: Minimal import overhead

## Security

- **No credentials in config**: Cloud credentials via environment variables
- **Secure defaults**: Sensible timeout values
- **Input validation**: All user input validated
- **Error messages**: No sensitive data in error messages

## Dependencies

### Required for CLI

```toml
[project.optional-dependencies]
cli = [
    "typer>=0.12.0",
    "rich>=13.0.0",
    "shellingham>=1.5.0",
]
```

### Optional for TUI

```toml
tui = [
    "textual>=0.50.0",
]
```

## Contributing

To add new commands:

1. Create command module in `src/alnor_sdk/cli/commands/`
2. Define Typer app with commands
3. Register in `src/alnor_sdk/cli/app.py`
4. Add tests
5. Update documentation

Example:
```python
# src/alnor_sdk/cli/commands/newcommand.py
import typer
app = typer.Typer(help="New feature")

@app.command("action")
def my_action():
    """Do something."""
    pass

# src/alnor_sdk/cli/app.py
from .commands import newcommand
app.add_typer(newcommand.app, name="newfeature")
```

## Versioning

CLI versioned with SDK:
- CLI version: `0.1.0`
- SDK version: `0.1.0`
- Shown with: `alnor --version`

## License

MIT License - same as SDK

## Credits

Built with:
- [Typer](https://typer.tiangolo.com/) by Sebastián Ramírez
- [Rich](https://rich.readthedocs.io/) by Will McGugan
- [Textual](https://textual.textualize.io/) by Will McGugan (for future TUI)

## Status

✅ **Complete and Ready for Use**

All planned features for the initial release have been implemented:
- Core CLI infrastructure
- Device management
- Control commands
- Zone management
- Real-time monitoring
- Multiple output formats
- Configuration system
- Documentation
- Examples

The CLI is fully functional and ready for end users.
