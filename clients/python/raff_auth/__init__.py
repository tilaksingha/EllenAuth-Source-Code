"""
RAFF AUTH — Python SDK (EllenAuth core, universal)
Spec constructor: RaffAuth(name, ownerid, secret, version, api_url)
Targets: EXE (PyInstaller single file), DLL (import as library), Web (Flask/Django localhost or internet), APK (Kivy/BeeWare)
DLL-safe: stateless HTTP, no file DB, no HttpListener, no EntryAssembly — mirrors KeyAuth flexibility

# Bootstrap (DLL injection analog):
#   auth = RaffAuth("raff2","TOUPPMTMC6","501b3d87e2...","2.5")
#   auth.init(); auth.check()   # works whether called from main() or dll entry
"""
import hashlib, platform, uuid, requests, hmac, os, re
from typing import Optional

class RaffAuthError(Exception): pass

class RaffAuth:
    def __init__(self, name: str, ownerid: str, secret: str, version: str = "1.0", api_url: str = "http://localhost:8000"):
        # Spec four: name, ownerid, secret, version — DLL-safe: stored in memory, no file
        self.name = name
        self.ownerid = ownerid
        self.secret = secret
        self.version = version
        self.api_url = api_url.rstrip("/")
        self.session_token: Optional[str] = None
        self.sessionid: Optional[str] = None  # compat alias
        self.initialized = False
        self._hwid = self.get_hwid()
        self.response = {"success": False, "message": ""}
        # enckey iv like KeyAuth: Guid(16) + "-" + secret for optional sig (not enforced)
        import secrets as _sec
        self._enckey = _sec.token_hex(8)[:16] + "-" + secret if secret else secret
        # Detect DLL mode: imported as library (not __main__)
        self.is_library = __name__ != "__main__" # simple heuristic; caller can override: auth.is_library = True

    def get_hwid(self) -> str:
        # Try Windows SID equivalent? On Windows try via wmic or fallback to hash
        # WindowsIdentity.GetCurrent().User.Value in C# => S-1-5-21-... ; in Python we emulate via hash that is stable per-machine
        # For injected DLL where most auths fail (they use Application.ExecutablePath), we use host-agnostic hash
        try:
            # Attempt Windows SID via ctypes (best effort)
            import ctypes as _ct
            # Not reliable, fallback to hash
        except: pass
        raw = f"{platform.node()}-{platform.processor()}-{uuid.getnode()}-{os.getenv('USERNAME','')}-{os.getenv('COMPUTERNAME','')}"
        try:
            raw += platform.platform()
        except: pass
        return hashlib.sha256(raw.encode()).hexdigest()[:32]

    def _headers(self):
        h = {"Content-Type": "application/json"}
        if self.secret: h["X-App-Secret"] = self.secret
        if self.ownerid: h["X-Owner-Id"] = self.ownerid
        return h

    def init(self) -> bool:
        url = f"{self.api_url}/api/v1/{self.name}/init"
        # Include hash/enckey like KeyAuth for parity, but server ignores missing
        payload = {"version": self.version, "secret": self.secret, "ownerid": self.ownerid, "enckey": self._enckey[:16], "hash": ""}
        try:
            r = requests.post(url, json=payload, headers=self._headers(), timeout=10)
            try: data = r.json()
            except: data = {}
            if r.status_code == 200 and data.get("success"):
                self.initialized = True
                self.response = {"success": True, "message": "Initialized"}
                # capture sessionid if present (KeyAuth compat)
                self.sessionid = data.get("sessionid") or data.get("sessionToken") or data.get("session_token") or (data.get("data",{}).get("init_token") if isinstance(data.get("data"), dict) else None)
                return True
            msg = data.get("message") or data.get("detail") or r.text[:200]
            self.response = {"success": False, "message": msg}
            raise RaffAuthError(f"Init failed: {msg}")
        except requests.RequestException as e:
            self.response = {"success": False, "message": str(e)}
            raise RaffAuthError(f"Init network: {e}")

    def CheckInit(self):
        if not self.initialized:
            raise RaffAuthError("Call init() first")

    def expirydaysleft(self, type: str, subscription_idx: int = 0) -> str:
        self.CheckInit()
        # Python SDK doesn't store subscriptions locally unless license/register returned expiry; use session expiry if available
        # For parity, return 0 if unknown
        return "0"

    def _ensure_init(self):
        if not self.initialized:
            try: self.init()
            except RaffAuthError: pass

    # ---------- License ----------
    def license(self, key: str, hwid: str | None = None) -> dict:
        self._ensure_init()
        self.CheckInit()
        hwid = hwid or self._hwid
        url = f"{self.api_url}/api/v1/{self.name}/license"
        payload = {"key": key, "hwid": hwid, "version": self.version, "ownerid": self.ownerid}
        r = requests.post(url, json=payload, headers=self._headers(), timeout=10)
        try: data = r.json()
        except: data = {"message": r.text}
        if r.status_code == 200 and data.get("success"):
            self.session_token = data.get("session_token") or data.get("sessionToken")
            self.sessionid = self.session_token
            self.response = {"success": True, "message": data.get("message","License ok")}
            return data
        msg = data.get("detail") or data.get("message") or r.text[:200]
        self.response = {"success": False, "message": msg}
        raise RaffAuthError(f"License failed: {msg}")

    # ---------- Register / Login (KeyAuth 3-field) ----------
    def register(self, username: str, password: str, key: str, hwid: str | None = None, subscription: str | None = None) -> dict:
        self.CheckInit()
        hwid = hwid or self._hwid
        url = f"{self.api_url}/api/v1/{self.name}/register"
        payload = {"username": username, "pass": password, "key": key, "hwid": hwid, "ownerid": self.ownerid}
        if subscription: payload["subscription"] = subscription
        r = requests.post(url, json=payload, headers=self._headers(), timeout=10)
        data = r.json() if r.headers.get("Content-Type","").startswith("application/json") else {"message": r.text}
        try: data = r.json()
        except: pass
        if r.status_code == 200 and data.get("success"):
            self.session_token = data.get("session_token")
            self.response = {"success": True, "message": "Registered"}
            return data
        msg = data.get("detail") or data.get("message") or r.text[:200]
        self.response = {"success": False, "message": msg}
        raise RaffAuthError(f"Register failed: {msg}")

    def login(self, username: str, password: str, hwid: str | None = None) -> dict:
        self.CheckInit()
        hwid = hwid or self._hwid
        url = f"{self.api_url}/api/v1/{self.name}/login"
        payload = {"username": username, "pass": password, "hwid": hwid, "ownerid": self.ownerid}
        r = requests.post(url, json=payload, headers=self._headers(), timeout=10)
        try: data = r.json()
        except: data = {"message": r.text}
        if r.status_code == 200 and data.get("success"):
            self.session_token = data.get("session_token")
            self.response = {"success": True, "message": "Login ok"}
            return data
        msg = data.get("detail") or data.get("message") or r.text[:200]
        self.response = {"success": False, "message": msg}
        raise RaffAuthError(f"Login failed: {msg}")

    def var(self, var_id: str) -> str:
        self.CheckInit()
        url = f"{self.api_url}/api/v1/{self.name}/var"
        payload = {"var_id": var_id, "session_token": self.session_token, "ownerid": self.ownerid}
        r = requests.post(url, json=payload, headers=self._headers(), timeout=10)
        data = r.json()
        if r.status_code == 200 and data.get("success"):
            return data.get("data",{}).get("value") or data.get("response") or data.get("message")
        raise RaffAuthError(data.get("detail") or data.get("message") or "Var failed")

    def setvar(self, var: str, data: str) -> bool:
        self.CheckInit()
        if not self.session_token: raise RaffAuthError("Not logged in")
        url = f"{self.api_url}/api/v1/{self.name}/setvar"
        payload = {"var": var, "data": data, "session_token": self.session_token, "ownerid": self.ownerid}
        r = requests.post(url, json=payload, headers=self._headers(), timeout=10)
        d = r.json()
        if r.status_code == 200 and d.get("success"): return True
        raise RaffAuthError(d.get("message") or "setvar failed")

    def getvar(self, var: str) -> str:
        self.CheckInit()
        if not self.session_token: raise RaffAuthError("Not logged in")
        url = f"{self.api_url}/api/v1/{self.name}/getvar"
        payload = {"var": var, "session_token": self.session_token, "ownerid": self.ownerid}
        r = requests.post(url, json=payload, headers=self._headers(), timeout=10)
        d = r.json()
        if r.status_code == 200 and d.get("success"):
            return d.get("response") or d.get("message")
        raise RaffAuthError(d.get("message") or "getvar failed")

    def fetchStats(self) -> dict:
        self.CheckInit()
        url = f"{self.api_url}/api/v1/{self.name}/fetchStats"
        payload = {"ownerid": self.ownerid, "secret": self.secret}
        r = requests.post(url, json=payload, headers=self._headers(), timeout=10)
        d = r.json()
        if r.status_code == 200 and d.get("success"): return d.get("appinfo",{})
        raise RaffAuthError(d.get("message") or "fetchStats failed")

    def validate(self) -> bool:
        if not self.session_token: return False
        url = f"{self.api_url}/api/v1/{self.name}/session/validate"
        payload = {"session_token": self.session_token, "ownerid": self.ownerid}
        r = requests.post(url, json=payload, headers=self._headers(), timeout=10)
        try: data = r.json()
        except: return False
        return bool(data.get("success"))

    def check(self) -> bool:
        ok = self.validate()
        if not ok: raise RaffAuthError("Session invalid")
        return True

    def checkblack(self) -> bool:
        self.CheckInit()
        url = f"{self.api_url}/api/v1/{self.name}/check-blacklist"
        payload = {"hwid": self._hwid, "ownerid": self.ownerid}
        r = requests.post(url, json=payload, headers=self._headers(), timeout=10)
        d = r.json()
        # success=False means blacklisted, check data.blacklisted
        if d.get("data",{}).get("blacklisted") is not None:
            return bool(d["data"]["blacklisted"])
        return not bool(d.get("success"))

    # Extra parity
    def logout(self) -> dict:
        self.CheckInit()
        if not self.session_token: raise RaffAuthError("No session")
        url = f"{self.api_url}/api/v1/{self.name}/logout"
        payload = {"session_token": self.session_token, "ownerid": self.ownerid}
        r = requests.post(url, json=payload, headers=self._headers(), timeout=10)
        d = r.json()
        if r.status_code == 200 and d.get("success"):
            self.session_token = None
            return d
        raise RaffAuthError(d.get("message") or "logout failed")

    def ban(self, reason: str | None = None) -> dict:
        self.CheckInit()
        url = f"{self.api_url}/api/v1/{self.name}/ban"
        payload = {"session_token": self.session_token, "reason": reason, "ownerid": self.ownerid}
        r = requests.post(url, json=payload, headers=self._headers(), timeout=10)
        d = r.json()
        if r.status_code == 200 and d.get("success"): return d
        raise RaffAuthError(d.get("message") or "ban failed")

    def upgrade(self, username: str, key: str) -> dict:
        self.CheckInit()
        url = f"{self.api_url}/api/v1/{self.name}/upgrade"
        payload = {"username": username, "key": key, "ownerid": self.ownerid}
        r = requests.post(url, json=payload, headers=self._headers(), timeout=10)
        d = r.json()
        if r.status_code == 200 and d.get("success"): return d
        raise RaffAuthError(d.get("message") or "upgrade failed")

    def log(self, message: str) -> dict:
        self.CheckInit()
        url = f"{self.api_url}/api/v1/{self.name}/log"
        payload = {"message": message, "pcuser": os.getenv("USERNAME") or os.getenv("USER") or "unknown", "session_token": self.session_token, "ownerid": self.ownerid}
        r = requests.post(url, json=payload, headers=self._headers(), timeout=10)
        return r.json()

    def webhook(self, webid: str, param: str = "", body: str = "", conttype: str = "") -> str:
        self.CheckInit()
        url = f"{self.api_url}/api/v1/{self.name}/webhook"
        payload = {"webid": webid, "param": param, "body": body, "conttype": conttype, "session_token": self.session_token, "ownerid": self.ownerid}
        r = requests.post(url, json=payload, headers=self._headers(), timeout=10)
        d = r.json()
        if r.status_code == 200 and d.get("success"): return d.get("response","")
        raise RaffAuthError(d.get("message") or "webhook failed")

    def download(self, fileid: str) -> bytes:
        self.CheckInit()
        url = f"{self.api_url}/api/v1/{self.name}/file"
        payload = {"fileid": fileid, "session_token": self.session_token, "ownerid": self.ownerid}
        r = requests.post(url, json=payload, headers=self._headers(), timeout=10)
        d = r.json()
        if r.status_code == 200 and d.get("success"):
            import base64
            return base64.b64decode(d.get("contents",""))
        raise RaffAuthError(d.get("message") or "download failed")

    def changeUsername(self, new_username: str) -> dict:
        self.CheckInit()
        url = f"{self.api_url}/api/v1/{self.name}/changeUsername"
        payload = {"session_token": self.session_token, "newUsername": new_username, "ownerid": self.ownerid}
        r = requests.post(url, json=payload, headers=self._headers(), timeout=10)
        d = r.json()
        if r.status_code == 200 and d.get("success"): return d
        raise RaffAuthError(d.get("message") or "changeUsername failed")

    def fetchOnline(self) -> list:
        self.CheckInit()
        url = f"{self.api_url}/api/v1/{self.name}/fetchOnline"
        payload = {"session_token": self.session_token, "ownerid": self.ownerid}
        r = requests.post(url, json=payload, headers=self._headers(), timeout=10)
        d = r.json()
        if r.status_code == 200 and d.get("success"): return d.get("users",[])
        raise RaffAuthError(d.get("message") or "fetchOnline failed")

    def chatsend(self, message: str, channel: str = "general") -> bool:
        self.CheckInit()
        if not self.session_token: raise RaffAuthError("Not logged in")
        url = f"{self.api_url}/api/v1/{self.name}/chatsend"
        payload = {"channel": channel, "message": message, "session_token": self.session_token, "ownerid": self.ownerid}
        r = requests.post(url, json=payload, headers=self._headers(), timeout=10)
        d = r.json()
        if r.status_code == 200 and d.get("success"): return True
        raise RaffAuthError(d.get("message") or "chatsend failed")

    def chatget(self, channel: str = "general") -> list:
        self.CheckInit()
        if not self.session_token: raise RaffAuthError("Not logged in")
        url = f"{self.api_url}/api/v1/{self.name}/chatget"
        payload = {"channel": channel, "session_token": self.session_token, "ownerid": self.ownerid}
        r = requests.post(url, json=payload, headers=self._headers(), timeout=10)
        d = r.json()
        if r.status_code == 200 and d.get("success"): return d.get("messages",[])
        raise RaffAuthError(d.get("message") or "chatget failed")

__all__ = ["RaffAuth", "RaffAuthError"]
