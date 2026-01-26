"""Test reading all registers for HRQ PremAir 450."""

import os
import sys
import requests
import json
import time

API_KEY = "qOrXms8sDP4wl/FnAu7igzG8AFXCn2ZU3yRGE9lQFvwFXTXjXEwHN69bDCB2NnZB"
BASE_URL = "https://api.connect2myhome.eu/v1"

username = os.getenv("ALNOR_CLOUD_USERNAME")
password = os.getenv("ALNOR_CLOUD_PASSWORD")

if not username or not password:
    print("Error: ALNOR_CLOUD_USERNAME and ALNOR_CLOUD_PASSWORD environment variables must be set")
    sys.exit(1)

# Authenticate
url = f"{BASE_URL}/user/auth"
params = {"apiKey": API_KEY, "username": username, "password": password}
response = requests.post(url, params=params, timeout=10)
session_id = response.json()["sessionId"]

# Get bridge and device
url = f"{BASE_URL}/bridge/list"
params = {"apiKey": API_KEY, "sessionId": session_id}
response = requests.get(url, params=params, timeout=10)
bridges = response.json()["bridges"]
bridge_id = bridges[0]["bridgeId"]

url = f"{BASE_URL}/bridge/devices"
params = {"apiKey": API_KEY, "sessionId": session_id, "bridgeId": bridge_id}
response = requests.get(url, params=params, timeout=10)
devices = response.json()["devices"]
device_id = devices[0]["deviceId"]

print(f"Device ID: {device_id[:40]}...")

# Try reading all registers for HRQ PremAir 450
all_registers = [
    41000,  # VENTILATION_SPEED
    41001,  # EXHAUST_FAN_SPEED_PERCENTAGE
    41002,  # SUPPLY_FAN_SPEED_PERCENTAGE
    41005,  # INDOOR_TEMPERATURE
    41007,  # OUTDOOR_TEMPERATURE
    41009,  # EXHAUST_TEMPERATURE
    41011,  # SUPPLY_TEMPERATURE
    41040,  # AIR_FILTER_DAYS_REMAINING
    41016,  # BYPASS_POSITION_STATUS
    41050,  # BYPASS_MODE_STATUS
    41013,  # PREHEATER_DEMAND
    41027,  # PREHEATER_AVAILABLE
    40103,  # FAULT_STATUS
    41003,  # FAULT_CODE
]

print(f"\nReading {len(all_registers)} registers...")

# Start read operation
url = f"{BASE_URL}/device/data/get"
params = {
    "apiKey": API_KEY,
    "sessionId": session_id,
    "deviceId": device_id,
    "registers": ",".join(map(str, all_registers))
}
response = requests.post(url, params=params, timeout=10)
data = response.json()
status_id = data["statusId"]

print(f"Status ID: {status_id}")

# Poll for completion
url = f"{BASE_URL}/device/data/get/status"
params = {
    "apiKey": API_KEY,
    "sessionId": session_id,
    "deviceId": device_id,
    "statusId": status_id
}

for i in range(30):
    time.sleep(1)
    response = requests.get(url, params=params, timeout=10)
    data = response.json()
    status = data.get("status")
    
    print(f"\nPoll {i+1}: Status={status}")
    
    if status == 5000:
        print("\n✓ SUCCESS! Got data:")
        result_data = data.get("data", [])
        for item in result_data:
            addr = item["address"]
            value = item["value"]
            print(f"  Register {addr}: {value}")
        break
    elif status == 105:
        print("  Status 105 (probably pending/in-progress)")
        continue
    else:
        print(f"  Full response: {json.dumps(data, indent=2)}")
        if "data" in data:
            break

