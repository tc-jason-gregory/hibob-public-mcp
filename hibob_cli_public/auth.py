import json
import os
import httpx

CONFIG_DIR = os.path.expanduser("~/.hibob-api")
CONFIG_FILE = os.path.join(CONFIG_DIR, "config.json")
BASE_URL = "https://api.hibob.com/v1/"


def load_config():
    if not os.path.exists(CONFIG_FILE):
        return {}
    with open(CONFIG_FILE) as f:
        return json.load(f)


def save_config(config):
    os.makedirs(CONFIG_DIR, exist_ok=True)
    with open(CONFIG_FILE, "w") as f:
        json.dump(config, f, indent=2)


def client():
    config = load_config()
    service_id = config.get("service_account_id", "")
    token = config.get("service_account_token", "")
    return httpx.Client(
        base_url=BASE_URL,
        auth=(service_id, token),
        headers={"Accept": "application/json"},
        timeout=30.0,
    )
