# Alnor Cloud API - Summary & Next Steps

## What We Discovered

### Cloud API Endpoints
- **Base URL**: `https://api.connect2myhome.eu/v1`
- **WebSocket**: `wss://gw.connect2myhome.eu/hccp`
- **API Key**: `qOrXms8sDP4wl/FnAu7igzG8AFXCn2ZU3yRGE9lQFvwFXTXjXEwHN69bDCB2NnZB`
- **API Version**: 0.9.0 (confirmed working)

### Architecture
```
Mobile App → Cloud REST API → Your Gateway (172.16.0.208) → MVHR Unit
                ↓
         WebSocket (real-time)
```

### API Operations Available

#### Authentication
```
POST /user/auth?username=X&password=Y&apiKey=KEY
Returns: {sessionId: "..."}
```

#### Device Control
```
# List bridges
GET /bridge/list?apiKey=KEY&sessionId=SESSION

# List devices
GET /bridge/devices?bridgeId=BRIDGE_ID&apiKey=KEY&sessionId=SESSION

# Read registers (async)
POST /device/data/get?deviceId=DEVICE_ID&registers=41000,41001&apiKey=KEY&sessionId=SESSION
Returns: {statusId: "..."}

# Check read status
GET /device/data/get/status?deviceId=DEVICE_ID&statusId=STATUS_ID&apiKey=KEY&sessionId=SESSION
Returns: {status: "completed", data: {...}}

# Write register (async)
POST /device/data/set?deviceId=DEVICE_ID&register=41500&values=3&apiKey=KEY&sessionId=SESSION
Returns: {statusId: "..."}

# Check write status
GET /device/data/set/status?deviceId=DEVICE_ID&statusId=STATUS_ID&apiKey=KEY&sessionId=SESSION
Returns: {status: "completed"}
```

### Modbus Registers for HRQ PremAir 450

#### Read Registers:
- `41000` - VENTILATION_SPEED (current mode value)
- `41001` - EXHAUST_FAN_SPEED_PERCENTAGE
- `41002` - SUPPLY_FAN_SPEED_PERCENTAGE
- `41005` - INDOOR_TEMPERATURE (divide by 10)
- `41007` - OUTDOOR_TEMPERATURE (divide by 10)
- `41009` - EXHAUST_TEMPERATURE (divide by 10)
- `41011` - SUPPLY_TEMPERATURE (divide by 10)
- `41040` - AIR_FILTER_DAYS_REMAINING
- `41016` - BYPASS_POSITION_STATUS
- `41050` - BYPASS_MODE_STATUS
- `41013` - PREHEATER_DEMAND
- `41027` - PREHEATER_AVAILABLE
- `40103` - FAULT_STATUS
- `41003` - FAULT_CODE

#### Write Registers:
- `41500` - VENTILATION_SPEED_SET
  - `1` = AWAY mode (low)
  - `3` = HOME mode (normal)
  - `5` = AUTO mode
  - `7` = PARTY mode (high)

## Authentication Issue

**Current Status**: Credentials are being rejected (error 10103)

**Possible Causes**:
1. Account not verified via email
2. Wrong username format (might not include @gmail.com)
3. Account created differently in the app
4. Password needs to be reset

## Next Steps

### Option 1: Fix Cloud Authentication (Recommended)

1. **Verify Account in Mobile App**:
   - Open Alnor mobile app
   - Go to Settings → Account
   - Check exact username shown
   - Try password reset if needed

2. **Check Email**:
   - Look for verification emails from alnor.eu, connect2myhome.eu
   - Click any verification links

3. **Test Again**:
   ```bash
   python test_with_real_credentials.py YOUR_CORRECT_USERNAME YOUR_PASSWORD
   ```

### Option 2: Enable Local Modbus Access

The gateway at 172.16.0.208 has port 502 closed. Check if there's a way to enable it:

1. **Physical Device**:
   - Look for buttons or switches on the gateway
   - Check for "pairing mode" or "local mode"
   - Check device manual for local access

2. **App Settings**:
   - Look in the app for "Local Access" or "Direct Connection" settings
   - Some gateways support both cloud and local modes

### Option 3: Explore WebSocket Protocol

If we can't get REST API working but you know it works in the app, we can:
1. Capture WebSocket traffic from the app
2. Implement WebSocket client in Python
3. Use `wss://gw.connect2myhome.eu/hccp` for real-time control

## Test Scripts Created

1. **test_with_real_credentials.py** - Full authentication and device control test
2. **test_cloud_api.py** - Basic cloud API functionality test
3. **test_auth_debug.py** - Debug authentication with different encodings
4. **test_gateway_modbus.py** - Test local Modbus TCP (port 502 closed)

## Integration Plan

Once authentication works, we'll:

1. **Add Cloud API to SDK**:
   ```python
   from alnor_sdk import AlnorCloudClient

   client = AlnorCloudClient(username, password)
   await client.login()

   devices = await client.get_devices()
   await client.set_mode(device_id, VentilationMode.HOME)
   state = await client.get_state(device_id)
   ```

2. **Add WebSocket Support** (optional):
   - Real-time state updates
   - Faster command response
   - Live sensor readings

3. **Unified API**:
   - Single client that works with both local Modbus (if enabled) and cloud
   - Automatic fallback between methods
   - Same API regardless of connection method

## Error Codes Reference

- `10103` - Invalid credentials
- `10100` - User not found
- `10102` - Account locked
- `400` - Bad request / Missing session
- `200` with `{error: X}` - Authentication succeeded but logical error

## Questions?

1. Can you check the exact username shown in your Alnor app?
2. Do you have any verification emails from Alnor/connect2myhome?
3. Does the app work normally for controlling your device?
4. Is there a "local mode" or "direct connection" setting in the app?
