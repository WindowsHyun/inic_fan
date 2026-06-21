"""Tuya cloud auth using iNIC app credentials (extracted from com.inic.robot APK)."""
from __future__ import annotations

import hashlib
import hmac
import json
import time
from typing import Any

import requests

APP_KEY = "d8hmuw55qankcxtfka9k"
APP_SECRET = "ejxp744ht4ke5g7qcht8shqx9m7x7h45"

REGION_HOSTS = {
    "us": "openapi.tuyaus.com",
    "eu": "openapi.tuyaeu.com",
    "cn": "openapi.tuyacn.com",
    "in": "openapi.tuyain.com",
}

# Korea accounts are typically on "us" region
DEFAULT_REGION = "us"


def _sign(client_id: str, access_token: str, t: str, secret: str) -> str:
    msg = client_id + access_token + t
    return hmac.new(secret.encode(), msg.encode(), hashlib.sha256).hexdigest().upper()


def _headers(access_token: str = "") -> dict:
    t = str(int(time.time() * 1000))
    return {
        "client_id": APP_KEY,
        "sign": _sign(APP_KEY, access_token, t, APP_SECRET),
        "sign_method": "HMAC-SHA256",
        "t": t,
        "access_token": access_token,
        "Content-Type": "application/json",
    }


class InicCloudError(Exception):
    pass


class InicCloud:
    def __init__(self, region: str = DEFAULT_REGION) -> None:
        host = REGION_HOSTS.get(region, REGION_HOSTS[DEFAULT_REGION])
        self._base = f"https://{host}"
        self._token: str = ""
        self._uid: str = ""

    # ------------------------------------------------------------------
    def _get(self, path: str) -> dict:
        r = requests.get(f"{self._base}{path}", headers=_headers(self._token), timeout=10)
        return r.json()

    def _post(self, path: str, body: dict) -> dict:
        r = requests.post(
            f"{self._base}{path}",
            headers=_headers(self._token),
            data=json.dumps(body),
            timeout=10,
        )
        return r.json()

    # ------------------------------------------------------------------
    def _base_token(self) -> None:
        resp = requests.get(
            f"{self._base}/v1.0/token?grant_type=1",
            headers=_headers(""),
            timeout=10,
        ).json()
        if not resp.get("success"):
            raise InicCloudError(f"Token error: {resp.get('msg', resp)}")
        self._token = resp["result"]["access_token"]

    # ------------------------------------------------------------------
    def login(self, email: str, password: str, country_code: str = "82") -> None:
        """Authenticate with iNIC app credentials. Raises InicCloudError on failure."""
        self._base_token()

        pwd_hash = hashlib.md5(password.encode()).hexdigest().upper()
        resp = self._post(
            f"/v1.0/apps/{APP_KEY}/user/login",
            {
                "country_code": country_code,
                "username": email,
                "password": pwd_hash,
                "from": "email",
            },
        )
        if not resp.get("success"):
            raise InicCloudError(f"Login failed: {resp.get('msg', resp)}")

        result = resp["result"]
        self._uid = result["uid"]
        self._token = result["access_token"]

    # ------------------------------------------------------------------
    def get_devices(self) -> list[dict[str, Any]]:
        """Return all devices. Each entry contains id, name, ip, local_key."""
        resp = self._get(f"/v1.0/users/{self._uid}/devices")
        if not resp.get("success"):
            raise InicCloudError(f"Device list error: {resp.get('msg', resp)}")
        devices = resp.get("result", [])
        # Ensure every device has a local_key; fetch individually if missing.
        for dev in devices:
            if not dev.get("local_key"):
                detail = self._get(f"/v1.0/devices/{dev['id']}")
                if detail.get("success"):
                    dev["local_key"] = detail["result"].get("local_key", "")
        return devices
