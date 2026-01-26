# Security Policy

## Reporting Security Issues

If you discover a security vulnerability in the Alnor SDK, please report it by creating a private security advisory on GitHub or by emailing the maintainers directly. Do not open a public issue for security vulnerabilities.

## Security Considerations

### API Key

The Alnor Cloud API key included in this SDK (`qOrXms8sDP4wl/FnAu7igzG8AFXCn2ZU3yRGE9lQFvwFXTXjXEwHN69bDCB2NnZB`) is **publicly known** and extracted from the official Alnor mobile application. It is used for identifying the client application to the Alnor Cloud API and is not considered sensitive.

**Important:** This API key alone does not grant access to devices or user accounts. User authentication (username and password) is still required for all cloud operations.

### Credential Storage

#### DO NOT hardcode credentials
Never hardcode your Alnor Cloud credentials (username/password) or Modbus device IPs directly in your code.

```python
# ❌ BAD - Hardcoded credentials
client = CloudClient(
    username="user@example.com",
    password="mypassword123"
)
```

#### DO use environment variables
Store credentials securely using environment variables or a secrets management system.

The SDK automatically loads credentials from environment variables:

```python
# ✅ GOOD - Automatic environment variable loading
from alnor_sdk.communication import AlnorCloudApi

# Credentials loaded automatically from ALNOR_CLOUD_USERNAME and ALNOR_CLOUD_PASSWORD
api = AlnorCloudApi()
```

Or explicitly from environment variables:

```python
# ✅ GOOD - Explicit environment variables
import os
from alnor_sdk.communication import AlnorCloudApi

api = AlnorCloudApi(
    username=os.environ["ALNOR_CLOUD_USERNAME"],
    password=os.environ["ALNOR_CLOUD_PASSWORD"]
)
```

Set environment variables in your shell:

```bash
export ALNOR_CLOUD_USERNAME=your-email@example.com
export ALNOR_CLOUD_PASSWORD=your-password
export ALNOR_DEVICE_HOST=192.168.1.100
```

Or use environment management tools appropriate for your deployment:
- Docker: `-e` flag or `env_file`
- Kubernetes: Secrets and ConfigMaps
- systemd: `Environment=` in service files
- Development: `.env` files with tools like `python-dotenv` (never commit these files!)

### Network Security

#### Modbus TCP Communication
- **No Encryption**: Modbus TCP does not provide encryption or authentication
- **Local Network Only**: Only use Modbus TCP on trusted local networks
- **Firewall Rules**: Configure firewall rules to restrict Modbus TCP access (port 502)
- **VPN/Tunnel**: For remote access, use a VPN or SSH tunnel instead of exposing Modbus ports to the internet

#### Cloud API Communication
- **HTTPS**: All Cloud API requests use HTTPS for encrypted communication
- **Session Management**: Sessions expire after a period of inactivity
- **Credentials**: Cloud credentials are sent only during authentication

### Dependency Security

#### Regular Updates
Keep dependencies up to date to receive security patches:

```bash
# Check for outdated packages
pip list --outdated

# Update specific package
pip install --upgrade alnor-sdk

# Update all dependencies
pip install --upgrade -r requirements.txt
```

#### Vulnerability Scanning
Use tools like `safety` or `pip-audit` to scan for known vulnerabilities:

```bash
# Install safety
pip install safety

# Scan dependencies
safety check

# Or use pip-audit
pip install pip-audit
pip-audit
```

### Code Security Best Practices

#### Input Validation
The SDK validates inputs for:
- Modbus register addresses (must be valid holding register addresses)
- Temperature values (reasonable ranges)
- Speed percentages (0-100)
- Device IDs and parameters

However, always validate user input before passing to the SDK.

#### Error Handling
The SDK uses custom exceptions for different error conditions:
- `ConnectionError`: Network or authentication failures
- `RegisterReadError`/`RegisterWriteError`: Modbus operation failures
- `DeviceNotFoundError`: Device not available
- `CommandTimeoutError`: Operation timeout

Handle exceptions appropriately and avoid exposing sensitive error details to end users.

```python
from alnor_sdk.exceptions import ConnectionError, CloudAuthenticationError

try:
    await client.connect()
except CloudAuthenticationError as e:
    # ❌ BAD - Exposes credentials in logs
    logger.error(f"Auth failed with username {username} and password {password}")

    # ✅ GOOD - Generic error message
    logger.error("Authentication failed. Please check your credentials.")
```

### Testing Security

#### Integration Tests
Integration tests require real credentials. Use environment variables:

```bash
# Set environment variables for testing
export ALNOR_DEVICE_HOST=192.168.1.100
export ALNOR_CLOUD_USERNAME=test@example.com
export ALNOR_CLOUD_PASSWORD=test_password

# Run integration tests
pytest tests/integration -m integration
```

#### Unit Tests
Unit tests use mocks and do not require real credentials or network access.

## Supported Versions

| Version | Supported          |
| ------- | ------------------ |
| 0.1.x   | :white_check_mark: |

## Security Updates

Security updates will be released as patch versions (e.g., 0.1.1) and documented in the [CHANGELOG](CHANGELOG.md).
