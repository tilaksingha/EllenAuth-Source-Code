"""
RAFF AUTH - Python Client SDK
Supports: EXE apps, DLL usage, Web (Flask/Django localhost)
Example:
    from raff_auth import RaffAuth
    auth = RaffAuth(app_name="MyApp", secret="...", version="1.0", api_url="http://localhost:8000")
    auth.init()
    auth.license("RAFF-XXXX-XXXX-XXXX-XXXX")
"""
import hashlib
import platform
import uuid
import requests
from typing import Optional

class RaffAuthError(Exception):
    pass

class RaffAuth:
    def __init__(self, app_name: str, owner_id: str | None = None, secret: str | None = None, version: str = "1.0", api_url: str = "http://localhost:8000"):
        self.app_name = app_name
        self.owner_id = owner_id  # kept for compatibility with KeyAuth style, not strictly needed
        self.secret = secret
        self.version = version
        self.api_url = api_url.rstrip("/")
        self.session_token: Optional[str] = None
        self.initialized = False
        self._hwid = self.get_hwid()

    def get_hwid(self) -> str:
        # Simple HWID: machine + platform
        raw = f"{platform.node()}-{platform.processor()}-{uuid.getnode()}"
        return hashlib.sha256(raw.encode()).hexdigest()[:32]

    def _headers(self):
        h = {"Content-Type": "application/json"}
        if self.secret:
            h["X-App-Secret"] = self.secret
        return h

    def init(self) -> bool:
        """Initialize app - validates version & secret."""
        url = f"{self.api_url}/api/v1/{self.app_name}/init"
        payload = {"version": self.version, "secret": self.secret}
        try:
            r = requests.post(url, json=payload, headers=self._headers(), timeout=10)
            data = r.json()
            if r.status_code == 200 and data.get("success"):
                self.initialized = True
                return True
            raise RaffAuthError(data.get("message", f"Init failed: {r.status_code}"))
        except requests.RequestException as e:
            raise RaffAuthError(f"Init network error: {e}")

    def license(self, key: str, hwid: str | None = None) -> dict:
        if not self.initialized:
            # auto-init
            try:
                self.init()
            except RaffAuthError:
                pass
        hwid = hwid or self._hwid
        url = f"{self.api_url}/api/v1/{self.app_name}/license"
        payload = {"key": key, "hwid": hwid, "version": self.version}
        r = requests.post(url, json=payload, headers=self._headers(), timeout=10)
        data = r.json()
        if r.status_code == 200 and data.get("success"):
            self.session_token = data.get("session_token")
            return data
        raise RaffAuthError(data.get("detail") or data.get("message") or f"License failed: {r.status_code}")

    def register(self, username: str, password: str, key: str, hwid: str | None = None) -> dict:
        hwid = hwid or self._hwid
        url = f"{self.api_url}/api/v1/{self.app_name}/register"
        payload = {"username": username, "password": password, "key": key, "hwid": hwid}
        r = requests.post(url, json=payload, headers=self._headers(), timeout=10)
        data = r.json()
        if r.status_code == 200 and data.get("success"):
            self.session_token = data.get("session_token")
            return data
        raise RaffAuthError(data.get("detail") or data.get("message") or f"Register failed: {r.status_code}")

    def login(self, username: str, password: str, hwid: str | None = None) -> dict:
        hwid = hwid or self._hwid
        url = f"{self.api_url}/api/v1/{self.app_name}/login"
        payload = {"username": username, "password": password, "hwid": hwid}
        r = requests.post(url, json=payload, headers=self._headers(), timeout=10)
        data = r.json()
        if r.status_code == 200 and data.get("success"):
            self.session_token = data.get("session_token")
            return data
        raise RaffAuthError(data.get("detail") or data.get("message") or f"Login failed: {r.status_code}")

    def var(self, var_id: str) -> str:
        url = f"{self.api_url}/api/v1/{self.app_name}/var"
        payload = {"var_id": var_id, "session_token": self.session_token}
        r = requests.post(url, json=payload, headers=self._headers(), timeout=10)
        data = r.json()
        if r.status_code == 200 and data.get("success"):
            return data["data"]["value"]
        raise RaffAuthError(data.get("detail") or data.get("message") or "Var fetch failed")

    def validate_session(self) -> bool:
        if not self.session_token:
            return False
        url = f"{self.api_url}/api/v1/{self.app_name}/session/validate"
        payload = {"session_token": self.session_token}
        r = requests.post(url, json=payload, headers=self._headers(), timeout=10)
        data = r.json()
        return bool(data.get("success"))

    def check_blacklist(self, hwid: str | None = None) -> bool:
        hwid = hwid or self._hwid
        url = f"{self.api_url}/api/v1/{self.app_name}/check-blacklist"
        payload = {"hwid": hwid}
        r = requests.post(url, json=payload, headers=self._headers(), timeout=10)
        data = r.json()
        return not data.get("success", True)  # True if blacklisted

__all__ = ["RaffAuth", "RaffAuthError"]
