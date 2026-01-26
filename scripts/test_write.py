"""Test writing to register."""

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

# Try writing to register 41500 (mode set)
print(f"\nWriting mode=3 (HOME) to register 41500...")

url = f"{BASE_URL}/device/data/set"
params = {
    "apiKey": API_KEY,
    "sessionId": session_id,
    "deviceId": device_id,
    "register": "41500",
    "values": "3"
}
response = requests.post(url, params=params, timeout=10)
data = response.json()
status_id = data["statusId"]

print(f"Status ID: {status_id}")

# Poll for completion
url = f"{BASE_URL}/device/data/set/status"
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
    print(f"  Full response: {json.dumps(data, indent=2)}")
    
    if status in (5000, "5000", "completed"):
        print("\n✓ Write completed!")
        break
    elif status == 2000:
        print("  Status 2000 - checking if this means success...")
        continue

