#!/usr/bin/env python3
"""Install nopCommerce via the web installation wizard."""
import urllib.request
import urllib.parse
import http.cookiejar
import re
import sys

BASE = "http://localhost:80"

# Set up cookie handling
cj = http.cookiejar.CookieJar()
opener = urllib.request.build_opener(
    urllib.request.HTTPCookieProcessor(cj),
    urllib.request.HTTPRedirectHandler()
)

# GET the install page to get the anti-forgery token
print("Fetching install page...")
resp = opener.open(BASE + "/install")
html = resp.read().decode("utf-8")

# Extract the __RequestVerificationToken
m = re.search(r'name="__RequestVerificationToken"\s+type="hidden"\s+value="([^"]+)"', html)
if not m:
    print("ERROR: Could not find __RequestVerificationToken")
    sys.exit(1)

token = m.group(1)
print(f"Got token: {token[:20]}...")

# Submit the install form
data = urllib.parse.urlencode({
    "AdminEmail": "admin@yourStore.com",
    "AdminPassword": "Admin123!",
    "ConfirmPassword": "Admin123!",
    "InstallSampleData": "false",
    "SubscribeNewsletters": "false",
    "DataProvider": "1",
    "CreateDatabaseIfNotExists": "true",
    "ServerName": "nopcommerce_mssql_server",
    "DatabaseName": "nopcommerce",
    "IntegratedSecurity": "false",
    "Username": "sa",
    "Password": "nopCommerce_db_password",
    "ConnectionStringRaw": "false",
    "UseCustomCollation": "false",
    "__RequestVerificationToken": token,
}).encode("utf-8")

print("Submitting installation form (this may take a few minutes)...")
req = urllib.request.Request(BASE + "/install", data=data, method="POST")
try:
    resp = opener.open(req, timeout=600)
    result = resp.read().decode("utf-8")
    final_url = resp.url
    status = resp.status
    print(f"Response URL: {final_url}")
    print(f"Response status: {status}")

    # Check for RestartUrl in the response (indicates success)
    if "RestartUrl" in result or "restartUrl" in result:
        print("SUCCESS: nopCommerce installed! (RestartUrl found)")
    elif final_url and ("install" not in final_url.lower()):
        print("SUCCESS: Redirected away from install page")
    else:
        # Look for validation errors
        errors = re.findall(r'validation-summary-errors[^>]*>(.*?)</div>', result, re.DOTALL)
        if errors:
            print("VALIDATION ERRORS:", errors[0][:500])
        else:
            # Print first part of response to diagnose
            print("Response body (first 3000 chars):")
            print(result[:3000])
except Exception as e:
    print(f"Exception: {e}")
    sys.exit(1)
