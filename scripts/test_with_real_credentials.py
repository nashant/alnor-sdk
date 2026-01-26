"""Test Alnor cloud API with real user credentials.

Usage:
    python test_with_real_credentials.py USERNAME PASSWORD
"""

import sys
import requests
import json
import time

# From decompiled code
API_KEY = "qOrXms8sDP4wl/FnAu7igzG8AFXCn2ZU3yRGE9lQFvwFXTXjXEwHN69bDCB2NnZB"
BASE_URL = "https://api.connect2myhome.eu/v1"


class AlnorCloudAPI:
    """Client for Alnor cloud REST API."""

    def __init__(self, api_key, base_url):
        self.api_key = api_key
        self.base_url = base_url
        self.session_id = None
        self.username = None

    def _headers(self):
        """Get request headers."""
        return {"Content-Type": "application/json"}

    def _params(self, extra_params=None):
        """Get request parameters including API key and session."""
        params = {"apiKey": self.api_key}
        if self.session_id:
            params["sessionId"] = self.session_id
        if extra_params:
            params.update(extra_params)
        return params

    def login(self, username, password):
        """Authenticate and get session ID."""
        url = f"{self.base_url}/user/auth"
        params = self._params({"username": username, "password": password})

        print(f"🔐 Authenticating as '{username}'...")
        response = requests.post(url, params=params, headers=self._headers(), timeout=10)

        if response.status_code == 200:
            data = response.json()

            # Check for error
            if "error" in data:
                error_code = data["error"]
                error_messages = {
                    10103: "Invalid credentials",
                    10100: "User not found",
                    10102: "Account locked",
                }
                msg = error_messages.get(error_code, f"Unknown error {error_code}")
                print(f"❌ Login failed: {msg}")
                return False

            self.session_id = data.get("sessionId")
            self.username = username

            if self.session_id:
                print(f"✅ Login successful!")
                print(f"   Session ID: {self.session_id[:20]}...")
                return True
            else:
                print(f"❌ No session ID in response: {data}")
                return False
        else:
            print(f"❌ HTTP {response.status_code}: {response.text}")
            return False

    def get_bridges(self):
        """Get list of user's bridges."""
        url = f"{self.base_url}/bridge/list"
        params = self._params()

        print(f"\n🌉 Getting bridge list...")
        response = requests.get(url, params=params, headers=self._headers(), timeout=10)

        if response.status_code == 200:
            data = response.json()
            bridges = data.get("bridges", [])

            if bridges:
                print(f"✅ Found {len(bridges)} bridge(s):")
                for i, bridge in enumerate(bridges):
                    bridge_id = bridge.get("bridgeId", "unknown")
                    name = bridge.get("name", "Unnamed")
                    print(f"   {i+1}. {name} (ID: {bridge_id})")
            else:
                print(f"⚠️  No bridges found")

            return bridges
        else:
            print(f"❌ HTTP {response.status_code}: {response.text}")
            return []

    def get_devices(self, bridge_id):
        """Get devices for a bridge."""
        url = f"{self.base_url}/bridge/devices"
        params = self._params({"bridgeId": bridge_id})

        print(f"\n🏠 Getting devices for bridge {bridge_id}...")
        response = requests.get(url, params=params, headers=self._headers(), timeout=10)

        if response.status_code == 200:
            data = response.json()
            devices = data.get("devices", [])

            if devices:
                print(f"✅ Found {len(devices)} device(s):")
                for i, device in enumerate(devices):
                    device_id = device.get("deviceId", "unknown")
                    name = device.get("name", "Unnamed")
                    product_id = device.get("productId", "unknown")
                    zone_name = device.get("zoneName", "No zone")
                    print(f"   {i+1}. {name}")
                    print(f"      ID: {device_id}")
                    print(f"      Product: {product_id}")
                    print(f"      Zone: {zone_name}")
            else:
                print(f"⚠️  No devices found")

            return devices
        else:
            print(f"❌ HTTP {response.status_code}: {response.text}")
            return []

    def read_registers(self, device_id, registers):
        """Read Modbus registers from device."""
        url = f"{self.base_url}/device/data/get"
        params = self._params({
            "deviceId": device_id,
            "registers": ",".join(map(str, registers))
        })

        print(f"\n📖 Reading registers {registers} from device...")
        response = requests.post(url, params=params, headers=self._headers(), timeout=10)

        if response.status_code == 200:
            data = response.json()
            status_id = data.get("statusId")
            print(f"   Request submitted (status ID: {status_id})")

            # Poll for result
            return self._poll_status(device_id, status_id, "device/data/get/status")
        else:
            print(f"❌ HTTP {response.status_code}: {response.text}")
            return None

    def write_register(self, device_id, register, values):
        """Write to Modbus register."""
        url = f"{self.base_url}/device/data/set"
        params = self._params({
            "deviceId": device_id,
            "register": register,
            "values": ",".join(map(str, values))
        })

        print(f"\n✏️  Writing {values} to register {register}...")
        response = requests.post(url, params=params, headers=self._headers(), timeout=10)

        if response.status_code == 200:
            data = response.json()
            status_id = data.get("statusId")
            print(f"   Request submitted (status ID: {status_id})")

            # Poll for result
            result = self._poll_status(device_id, status_id, "device/data/set/status")
            return result is not None
        else:
            print(f"❌ HTTP {response.status_code}: {response.text}")
            return False

    def _poll_status(self, device_id, status_id, endpoint, max_attempts=20):
        """Poll for operation status."""
        url = f"{self.base_url}/{endpoint}"
        params = self._params({
            "deviceId": device_id,
            "statusId": status_id
        })

        for attempt in range(max_attempts):
            time.sleep(0.5)
            response = requests.get(url, params=params, headers=self._headers(), timeout=10)

            if response.status_code == 200:
                data = response.json()
                status = data.get("status", "unknown")

                if status == "completed":
                    print(f"✅ Operation completed")
                    if "data" in data:
                        print(f"   Data: {json.dumps(data['data'], indent=6)}")
                    return data.get("data", {})
                elif status == "failed":
                    print(f"❌ Operation failed: {data.get('message', 'Unknown error')}")
                    return None
                elif status in ("pending", "inProgress"):
                    print(f"   ⏳ {status}... ({attempt+1}/{max_attempts})")
                else:
                    print(f"   ⚠️  Unknown status: {status}")

        print(f"❌ Timeout after {max_attempts} attempts")
        return None


def main():
    """Main test function."""
    if len(sys.argv) < 3:
        print("Usage: python test_with_real_credentials.py USERNAME PASSWORD")
        print("\nUse the same username and password you use in the Alnor mobile app.")
        sys.exit(1)

    username = sys.argv[1]
    password = sys.argv[2]

    print("=" * 60)
    print("  Alnor Cloud API Test")
    print("=" * 60)

    api = AlnorCloudAPI(API_KEY, BASE_URL)

    # Step 1: Login
    if not api.login(username, password):
        print("\n❌ Authentication failed. Check your credentials.")
        sys.exit(1)

    # Step 2: Get bridges
    bridges = api.get_bridges()
    if not bridges:
        print("\n❌ No bridges found. Do you have a gateway device registered?")
        sys.exit(1)

    # Step 3: Get devices
    bridge = bridges[0]
    bridge_id = bridge.get("bridgeId") if isinstance(bridge, dict) else bridge
    devices = api.get_devices(bridge_id)

    if not devices:
        print("\n❌ No devices found on bridge.")
        sys.exit(1)

    # Step 4: Read from first device
    device = devices[0]
    device_id = device.get("deviceId") if isinstance(device, dict) else device

    print(f"\n{'=' * 60}")
    print(f"  Testing Device: {device.get('name', 'Unknown')}")
    print(f"{'=' * 60}")

    # Read ventilation registers
    print("\n📊 Reading device status...")
    data = api.read_registers(device_id, [
        41000,  # VENTILATION_SPEED
        41001,  # FAN_SPEED
        41003,  # VENTILATION_MODE
    ])

    if data:
        print(f"\n🎉 SUCCESS! Device is accessible via cloud API.")
        print(f"\nNext steps:")
        print(f"  1. To control the device, use: api.write_register(device_id, 41500, [mode_value])")
        print(f"  2. Mode values: 1=AWAY, 3=HOME, 5=AUTO, 7=PARTY")
    else:
        print(f"\n⚠️  Could not read device data.")


if __name__ == "__main__":
    main()
