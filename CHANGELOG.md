# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [0.3.1] - 2026-01-27

### Fixed
- **Mode Detection Bug**: Fixed ventilation mode always showing as "nothing" for Heat Recovery Units
  - Register 41000 was incorrectly normalized as temperature, breaking mode value parsing
  - Removed 41000 from temperature normalization (it's VENTILATION_SPEED for HRUs, not temperature)
  - Mode is now correctly detected (e.g., "home", "away", "auto", "party")

## [0.3.0] - 2026-01-27

### Added
- **Type-Safe API Responses**: Cloud API methods now return Pydantic model objects instead of raw dictionaries
  - `get_bridges()` returns `List[Bridge]` objects
  - `get_devices()` returns `List[Device]` objects with automatic product type mapping
  - `list_zones()` returns `List[Zone]` objects
  - `create_zone()`, `update_zone()` return `Zone` objects
  - `update_bridge_name()` returns `Bridge` object
- **New Bridge Model**: Added `Bridge` model to represent gateway devices
- **Enhanced Device Model**: Added `zone_name` field and made `host` optional for cloud devices
- **Comprehensive Tests**: Added 10 new tests for API response parsing

### Changed
- Cloud API methods now skip devices with unknown product types or bridge devices
- Improved type safety across all Cloud API methods

## [0.2.0] - 2026-01-26

### Fixed
- **Temperature Display Bug**: Fixed Cloud API temperature values displaying as 1/10th their actual value
  - Cloud API returns temperature in Celsius (e.g., 21.5°C) while Modbus returns raw values (215)
  - Updated `CloudClient` to normalize temperature values to match Modbus format
  - Affects all temperature sensors: indoor, outdoor, exhaust, supply, and ambient
  - Added comprehensive tests for temperature normalization

### Changed
- Fixed pytest fixture scope issue for `event_loop_policy` (now session-scoped)

## [Unreleased] - In Development

This SDK is currently in development.

**Testing Status**: Currently tested only with **HRU-PremAir-450** via **Cloud API**. Modbus TCP functionality is untested.

### Features

- **Command-Line Interface (CLI)**: Complete CLI tool for controlling devices from the terminal
  - Device management: `alnor device list/connect/status/disconnect/rename`
  - Device control: `alnor control speed/mode/temperature`
  - Zone management: `alnor zone list/create/add/remove/control/status/delete/rename`
  - Real-time monitoring: `alnor monitor` with live updates
  - Beautiful terminal output with Rich formatting (tables, colors, progress bars)
  - JSON output support for scripting: `--json` flag on all commands
  - Configuration persistence at `~/.config/alnor/config.json`
  - Shell completion support for Bash, Zsh, and Fish
  - Installation: `pip install alnor-sdk[cli]`
  - Documentation: `docs/CLI.md`
  - Examples: `examples/cli_automation.sh`, `examples/cli_programmatic.py`
- **Dual connection modes**: Control devices via local Modbus TCP or remote Cloud API
  - `ModbusClient`: Register-based local connection
  - `CloudClient`: Register-based cloud connection (works identically to ModbusClient)
  - `AlnorCloudApi`: Low-level HTTP API for authentication and device discovery
- **Tested devices**:
  - HRU-PremAir-450 (Heat Recovery Unit) via Cloud API
- **Async/await API**: Full asyncio support for non-blocking I/O
- **Type-safe**: Protocol-based architecture with comprehensive type hints (Python 3.13+)
- **Unified interface**: Both ModbusClient and CloudClient implement RegisterClientProtocol
- **Environment variables**: Auto-load cloud credentials from environment variables
- **Comprehensive testing**: Unit and integration test suites with 80%+ coverage
- **Well documented**: Quick start guide, API reference, security best practices, CLI guide

### Requirements

- Python 3.13+
- pymodbus >= 3.6.0
- pydantic >= 2.0
- aiohttp >= 3.9.0
