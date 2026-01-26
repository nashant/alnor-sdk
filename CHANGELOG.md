# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased] - In Development

This SDK is currently in development and has not been released yet.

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
