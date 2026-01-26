"""Debug the status code 5000."""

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
data = response.json()
session_id = data["sessionId"]

print(f"Session ID: {session_id[:20]}...")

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

print(f"\nDevice ID: {device_id[:40]}...")

# Start read operation
url = f"{BASE_URL}/device/data/get"
params = {
    "apiKey": API_KEY,
    "sessionId": session_id,
    "deviceId": device_id,
    "registers": "41000,41001,41002"
}
response = requests.post(url, params=params, timeout=10)
data = response.json()
status_id = data["statusId"]

print(f"Status ID: {status_id}")

# Poll and dump full response
url = f"{BASE_URL}/device/data/get/status"
params = {
    "apiKey": API_KEY,
    "sessionId": session_id,
    "deviceId": device_id,
    "statusId": status_id
}

for i in range(5):
    time.sleep(1)
    response = requests.get(url, params=params, timeout=10)
    data = response.json()
    print(f"\n=== Poll {i+1} ===")
    print(f"HTTP Status: {response.status_code}")
    print(f"Full Response: {json.dumps(data, indent=2)}")
    
    if data.get("status") not in (5000, "5000"):
        break
