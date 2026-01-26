# Utility Scripts

This directory contains development and debugging scripts used during SDK development. These are **NOT** part of the official SDK API and are provided as-is for reference and debugging purposes.

## ⚠️ Security Warning

**Many of these scripts may contain hardcoded credentials or IP addresses.** These were used during development and testing. Before using any script:

1. Review the code for hardcoded credentials
2. Replace any credentials with environment variables
3. Set environment variables in your shell or deployment environment

See the main [SECURITY.md](../SECURITY.md) for credential management best practices.

## Script Categories

### Integration Test Scripts (`test_*.py`)

Debug and integration test scripts used to test various aspects of the SDK:

- `test_all_registers.py` - Tests reading all Modbus registers
- `test_auth_debug.py` - Debugs cloud authentication
- `test_cloud_api.py` - Tests cloud API endpoints
- `test_device.py` - Tests device connection and control
- `test_gateway_modbus.py` - Tests gateway Modbus functionality
- `test_open_ports.py` - Tests for open Modbus ports
- `test_register_check.py` - Validates register addresses
- `test_status_debug.py` - Debugs status polling
- `test_udp_discovery.py` - Tests UDP device discovery
- `test_with_real_credentials.py` - Full integration test with real devices
- `test_write.py` - Tests register write operations

### Utility Scripts

Scripts for managing devices and cloud resources:

- `control_mode.py` - Control device ventilation modes
- `manage_zones.py` - Manage cloud zones
- `rename_bridge.py` - Rename cloud bridge/gateway
- `rename_device.py` - Rename cloud device

## Usage

These scripts are for **development and debugging only**. For production use, refer to:

- **Examples**: See the [examples/](../examples/) directory for proper SDK usage examples
- **Tests**: See the [tests/](../tests/) directory for the official test suite
- **Documentation**: See the main [README.md](../README.md) for SDK documentation

## Recommendations

Instead of using these scripts directly:

1. **For testing**: Use the official test suite in `tests/`
2. **For examples**: Use the examples in `examples/`
3. **For integration testing**: Write your own tests using `pytest` with the test infrastructure in `tests/conftest.py`
4. **For utilities**: Import and use the SDK classes directly in your own scripts

## Migrating Scripts to Use Environment Variables

If you want to use these scripts, update them to load credentials from environment variables:

```python
# Before (hardcoded - INSECURE)
username = "user@example.com"
password = "mypassword"

# After (environment variables - SECURE)
import os
username = os.environ["ALNOR_CLOUD_USERNAME"]
password = os.environ["ALNOR_CLOUD_PASSWORD"]

# Or use AlnorCloudApi's automatic loading
from alnor_sdk.communication import AlnorCloudApi
api = AlnorCloudApi()  # Loads from env vars automatically
```

Then set your credentials as environment variables:
```bash
export ALNOR_CLOUD_USERNAME=your-email@example.com
export ALNOR_CLOUD_PASSWORD=your-password
export ALNOR_DEVICE_HOST=192.168.1.100
```
