"""Check if we can register or recover account."""

import os
import sys
import requests

API_KEY = "qOrXms8sDP4wl/FnAu7igzG8AFXCn2ZU3yRGE9lQFvwFXTXjXEwHN69bDCB2NnZB"
BASE_URL = "https://api.connect2myhome.eu/v1"

email = os.getenv("ALNOR_CLOUD_USERNAME")

if not email:
    print("Error: ALNOR_CLOUD_USERNAME environment variable must be set")
    sys.exit(1)

print("Checking account status...\n")

# Try username recovery (this might tell us if account exists)
print("=" * 60)
print("Attempting username recovery to check if account exists")
print("=" * 60)
url = f"{BASE_URL}/user/recoverUsername"
params = {
    "apiKey": API_KEY,
    "email": email,
    "languageCode": "en"
}
response = requests.post(url, params=params, timeout=10)
print(f"Status: {response.status_code}")
print(f"Response: {response.text}")
print()

# Check what error codes mean
print("Error code meanings:")
print("  10103 = Invalid credentials")
print("  10100 = User not found")
print("  10102 = Account locked")
print("  400 = Bad request / Missing session")
print()

print("=" * 60)
print("IMPORTANT NOTES:")
print("=" * 60)
print()
print("The credentials are being rejected by the API.")
print()
print("Possible reasons:")
print("  1. You might need to create an account in the Alnor app first")
print("  2. The app might use a different login (not email-based)")
print("  3. Your account might be pending email verification")
print()
print("Please check:")
print("  • Open the Alnor mobile app")
print("  • Check if you're logged in")
print("  • Check your login credentials in the app settings")
print("  • Look for any verification emails from Alnor/connect2myhome.eu")
