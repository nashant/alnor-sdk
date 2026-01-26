"""Test the Alnor cloud REST API."""

import requests
import json
import time

# From decompiled code
API_KEY = "qOrXms8sDP4wl/FnAu7igzG8AFXCn2ZU3yRGE9lQFvwFXTXjXEwHN69bDCB2NnZB"
BASE_URL = "https://api.connect2myhome.eu/v1"

# Test credentials from decompiled code
TEST_USER = "dennis"
TEST_PASS = "dennisvermeulen"


class AlnorCloudAPI:
    """Client for Alnor cloud REST API."""

    def __init__(self, api_key, base_url):
        self.api_key = api_key
        self.base_url = base_url
        self.session_id = None
        self.username = None

    def _headers(self):
        """Get request headers."""
        headers = {
            "Content-Type": "application/json",
        }
        return headers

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

        print(f"\n=== Authenticating as {username} ===")
        response = requests.post(url, params=params, headers=self._headers())

        print(f"Status: {response.status_code}")
        print(f"Response: {response.text[:200]}")

        if response.status_code == 200:
            data = response.json()
            self.session_id = data.get("sessionId")
            self.username = username
            print(f"✓ Login successful! Session ID: {self.session_id}")
            return True
        else:
            print(f"✗ Login failed: {response.text}")
            return False

    def get_bridges(self):
        """Get list of user's bridges."""
        url = f"{self.base_url}/bridge/list"
        params = self._params()

        print(f"\n=== Getting bridge list ===")
        response = requests.get(url, params=params, headers=self._headers())

        print(f"Status: {response.status_code}")

        if response.status_code == 200:
            data = response.json()
            print(f"Response: {json.dumps(data, indent=2)}")
            return data.get("bridges", [])
        else:
            print(f"✗ Failed: {response.text}")
            return []

    def get_devices(self, bridge_id):
        """Get devices for a bridge."""
        url = f"{self.base_url}/bridge/devices"
        params = self._params({"bridgeId": bridge_id})

        print(f"\n=== Getting devices for bridge {bridge_id} ===")
        response = requests.get(url, params=params, headers=self._headers())

        print(f"Status: {response.status_code}")

        if response.status_code == 200:
            data = response.json()
            print(f"Response: {json.dumps(data, indent=2)}")
            return data.get("devices", [])
        else:
            print(f"✗ Failed: {response.text}")
            return []

    def read_registers(self, device_id, registers):
        """Read Modbus registers from device (async operation)."""
        url = f"{self.base_url}/device/data/get"
        params = self._params({
            "deviceId": device_id,
            "registers": ",".join(map(str, registers))
        })

        print(f"\n=== Reading registers {registers} from device {device_id} ===")
        response = requests.post(url, params=params, headers=self._headers())

        print(f"Status: {response.status_code}")

        if response.status_code == 200:
            data = response.json()
            status_id = data.get("statusId")
            print(f"✓ Request sent, status ID: {status_id}")

            # Poll for result
            return self._poll_read_status(device_id, status_id)
        else:
            print(f"✗ Failed: {response.text}")
            return None

    def _poll_read_status(self, device_id, status_id, max_attempts=10):
        """Poll for read register status."""
        url = f"{self.base_url}/device/data/get/status"
        params = self._params({
            "deviceId": device_id,
            "statusId": status_id
        })

        for attempt in range(max_attempts):
            time.sleep(0.5)
            response = requests.get(url, params=params, headers=self._headers())

            if response.status_code == 200:
                data = response.json()
                status = data.get("status")

                if status == "completed":
                    print(f"✓ Read completed: {data.get('data', {})}")
                    return data.get("data", {})
                elif status == "failed":
                    print(f"✗ Read failed: {data}")
                    return None
                else:
                    print(f"  Polling... status={status}")

        print(f"✗ Timeout waiting for read")
        return None

    def write_register(self, device_id, register, values):
        """Write to Modbus register (async operation)."""
        url = f"{self.base_url}/device/data/set"
        params = self._params({
            "deviceId": device_id,
            "register": register,
            "values": ",".join(map(str, values))
        })

        print(f"\n=== Writing {values} to register {register} on device {device_id} ===")
        response = requests.post(url, params=params, headers=self._headers())

        print(f"Status: {response.status_code}")

        if response.status_code == 200:
            data = response.json()
            status_id = data.get("statusId")
            print(f"✓ Request sent, status ID: {status_id}")

            # Poll for result
            return self._poll_write_status(device_id, status_id)
        else:
            print(f"✗ Failed: {response.text}")
            return False

    def _poll_write_status(self, device_id, status_id, max_attempts=10):
        """Poll for write register status."""
        url = f"{self.base_url}/device/data/set/status"
        params = self._params({
            "deviceId": device_id,
            "statusId": status_id
        })

        for attempt in range(max_attempts):
            time.sleep(0.5)
            response = requests.get(url, params=params, headers=self._headers())

            if response.status_code == 200:
                data = response.json()
                status = data.get("status")

                if status == "completed":
                    print(f"✓ Write completed successfully")
                    return True
                elif status == "failed":
                    print(f"✗ Write failed: {data}")
                    return False
                else:
                    print(f"  Polling... status={status}")

        print(f"✗ Timeout waiting for write")
        return False


def main():
    """Test the cloud API."""
    api = AlnorCloudAPI(API_KEY, BASE_URL)

    # Try to login with test credentials
    if not api.login(TEST_USER, TEST_PASS):
        print("\n❌ Cannot proceed without authentication")
        return

    # Get bridges
    bridges = api.get_bridges()

    if not bridges:
        print("\n❌ No bridges found")
        return

    # Get devices for first bridge
    bridge_id = bridges[0].get("bridgeId") if isinstance(bridges[0], dict) else bridges[0]
    devices = api.get_devices(bridge_id)

    if not devices:
        print("\n❌ No devices found")
        return

    # Try to read from first device
    device_id = devices[0].get("deviceId") if isinstance(devices[0], dict) else devices[0]

    # Read ventilation speed (register 41000)
    data = api.read_registers(device_id, [41000, 41001, 41003])

    if data:
        print(f"\n✅ Successfully read device data!")


if __name__ == "__main__":
    main()
