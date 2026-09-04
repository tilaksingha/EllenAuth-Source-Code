"""
RAFF AUTH — Python SDK (rewritten from scratch, KeyAuth-style)
Spec constructor: RaffAuth(name, ownerid, secret, version, api_url)
Targets: EXE (PyInstaller), DLL (import), Web (Flask/Django localhost or internet)
"""
import hashlib, platform, uuid, requests
from typing import Optional

class RaffAuthError(Exception): pass

class RaffAuth:
    def __init__(self, name: str, ownerid: str, secret: str, version: str = "1.0", api_url: str = "http://localhost:8000"):
        # Spec four: name, ownerid, secret, version
        self.name = name
        self.ownerid = ownerid
        self.secret = secret
        self.version = version
        self.api_url = api_url.rstrip("/")
        self.session_token: Optional[str] = None
        self.initialized = False
        self._hwid = self.get_hwid()

    def get_hwid(self) -> str:
        raw = f"{platform.node()}-{platform.processor()}-{uuid.getnode()}"
        return hashlib.sha256(raw.encode()).hexdigest()[:32]

    def _headers(self):
        h = {"Content-Type": "application/json"}
        if self.secret: h["X-App-Secret"] = self.secret
        if self.ownerid: h["X-Owner-Id"] = self.ownerid
        return h

    def init(self) -> bool:
        url = f"{self.api_url}/api/v1/{self.name}/init"
        payload = {"version": self.version, "secret": self.secret}
        try:
            r = requests.post(url, json=payload, headers=self._headers(), timeout=10)
            data = r.json()
            if r.status_code == 200 and data.get("success"):
                self.initialized = True
                return True
            raise RaffAuthError(data.get("message", f"Init failed {r.status_code}"))
        except requests.RequestException as e:
            raise RaffAuthError(f"Init network: {e}")

    def license(self, key: str, hwid: str | None = None) -> dict:
        if not self.initialized:
            try: self.init()
            except RaffAuthError: pass
        hwid = hwid or self._hwid
        url = f"{self.api_url}/api/v1/{self.name}/license"
        payload = {"key": key, "hwid": hwid, "version": self.version}
        r = requests.post(url, json=payload, headers=self._headers(), timeout=10)
        data = r.json()
        if r.status_code == 200 and data.get("success"):
            self.session_token = data.get("session_token")
            return data
        raise RaffAuthError(data.get("detail") or data.get("message") or f"License {r.status_code}")

    def var(self, var_id: str) -> str:
        url = f"{self.api_url}/api/v1/{self.name}/var"
        payload = {"var_id": var_id, "session_token": self.session_token}
        r = requests.post(url, json=payload, headers=self._headers(), timeout=10)
        data = r.json()
        if r.status_code == 200 and data.get("success"): return data["data"]["value"]
        raise RaffAuthError(data.get("detail") or data.get("message") or "Var failed")

    def validate(self) -> bool:
        if not self.session_token: return False
        url = f"{self.api_url}/api/v1/{self.name}/session/validate"
        payload = {"session_token": self.session_token}
        r = requests.post(url, json=payload, headers=self._headers(), timeout=10)
        data = r.json()
        return bool(data.get("success"))

    # alias for KeyAuth compat
    def check(self) -> bool: return self.validate()

__all__ = ["RaffAuth", "RaffAuthError"]
