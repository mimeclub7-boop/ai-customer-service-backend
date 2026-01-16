import secrets
import json
import os
from fastapi import Security, HTTPException, status, Header

API_KEY_FILE = "data/api_keys.json"

def load_keys():
    if not os.path.exists(API_KEY_FILE):
        return {}
    with open(API_KEY_FILE, "r") as f:
        try:
            return json.load(f)
        except:
            return {}

def save_keys(keys):
    with open(API_KEY_FILE, "w") as f:
        json.dump(keys, f, indent=2)

def generate_api_key(name: str):
    keys = load_keys()
    new_key = f"sk-proj-{secrets.token_urlsafe(16)}"
    keys[new_key] = {"name": name, "Active": True}
    save_keys(keys)
    return new_key

def get_api_key(x_api_key: str = Header(..., description="API Key required for access")):
    """Dependency to validate API key header."""
    keys = load_keys()
    if x_api_key not in keys or not keys[x_api_key].get("Active"):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or inactive API Key",
        )
    return x_api_key

# Initialize with a default key if none exist (for ease of use)
if not os.path.exists(API_KEY_FILE):
    os.makedirs("data", exist_ok=True)
    # Create a fixed key for demo purposes
    keys = {}
    keys["sk-proj-default-demo-key"] = {"name": "Default Demo Key", "Active": True}
    save_keys(keys)
