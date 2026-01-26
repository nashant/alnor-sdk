"""Debug authentication with proper URL encoding."""

import os
import sys
import requests
from urllib.parse import quote

# From decompiled code
API_KEY = "qOrXms8sDP4wl/FnAu7igzG8AFXCn2ZU3yRGE9lQFvwFXTXjXEwHN69bDCB2NnZB"
BASE_URL = "https://api.connect2myhome.eu/v1"

username = os.getenv("ALNOR_CLOUD_USERNAME")
password = os.getenv("ALNOR_CLOUD_PASSWORD")

if not username or not password:
    print("Error: ALNOR_CLOUD_USERNAME and ALNOR_CLOUD_PASSWORD environment variables must be set")
    sys.exit(1)

print("Testing authentication with different encoding strategies...\n")

# Strategy 1: No encoding (let requests handle it)
print("=" * 60)
print("Strategy 1: Let requests handle encoding")
print("=" * 60)
url = f"{BASE_URL}/user/auth"
params = {
    "apiKey": API_KEY,
    "username": username,
    "password": password
}
response = requests.post(url, params=params, timeout=10)
print(f"Status: {response.status_code}")
print(f"Response: {response.text}")
print()

# Strategy 2: Manual URL encoding
print("=" * 60)
print("Strategy 2: Manual URL encoding")
print("=" * 60)
params = {
    "apiKey": API_KEY,
    "username": quote(username, safe=''),
    "password": quote(password, safe='')
}
response = requests.post(url, params=params, timeout=10)
print(f"Status: {response.status_code}")
print(f"Response: {response.text}")
print()

# Strategy 3: Email as-is, encode password
print("=" * 60)
print("Strategy 3: Email as-is, encode password only")
print("=" * 60)
params = {
    "apiKey": API_KEY,
    "username": username,
    "password": quote(password, safe='')
}
response = requests.post(url, params=params, timeout=10)
print(f"Status: {response.status_code}")
print(f"Response: {response.text}")
print()

# Strategy 4: Check if account exists
print("=" * 60)
print("Strategy 4: Checking user details endpoint")
print("=" * 60)
url = f"{BASE_URL}/user/details"
params = {
    "apiKey": API_KEY,
    "username": username
}
response = requests.get(url, params=params, timeout=10)
print(f"Status: {response.status_code}")
print(f"Response: {response.text}")
print()

# Strategy 5: Try to check API version (no auth required)
print("=" * 60)
print("Strategy 5: Check API version (no auth)")
print("=" * 60)
url = f"{BASE_URL}/version"
params = {"apiKey": API_KEY}
response = requests.get(url, params=params, timeout=10)
print(f"Status: {response.status_code}")
print(f"Response: {response.text}")
