#!/usr/bin/env python3
import requests
import json

# Login
response = requests.post(
    "http://localhost:8000/api/v1/auth/login",
    json={"email": "admin@sics.coza", "password": "TestPassword123"}
)
token = response.json()["access_token"]
print(f"Token: {token[:50]}...")

# Try CSV export
headers = {"Authorization": f"Bearer {token}"}
response = requests.get(
    "http://localhost:8000/api/v1/leads/export/csv?organization_id=2",
    headers=headers
)
print(f"CSV Status: {response.status_code}")

# Try Excel export
response = requests.get(
    "http://localhost:8000/api/v1/leads/export/excel?organization_id=2",
    headers=headers
)
print(f"Excel Status: {response.status_code}")
print(f"Excel Response: {response.text[:500]}")
