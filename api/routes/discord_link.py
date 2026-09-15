"""
RAFF AUTH — Discord Link Code routes (Spec 1)
Separate router for /api/discord/* to match spec's URL contract.
"""
from datetime import datetime, timezone, timedelta
from fastapi import APIRouter, HTTPException, Request
from pydantic import BaseModel
from config import settings
from api.mongo import get_mongo
from common.crypto import verify_password
import secrets, string, re

router = APIRouter(prefix="/api/discord", tags=["discord"])

def _sanitize(docs):
    import datetime as dt
    try:
        from bson import ObjectId
    except ImportError:
        ObjectId = None
    def _conv(v):
        if ObjectId and isinstance(v, ObjectId):
            return str(v)
        if isinstance(v, dt.datetime):
            return v.isoformat()
        return v
    def _one(d):
        if d is None: return None
        nd={}
        for k,v in d.items():
            if isinstance(v, dict): nd[k]=_one(v)
            elif isinstance(v, list): nd[k]=[_one(x) if isinstance(x, dict) else _conv(x) for x in v]
            else: nd[k]=_conv(v)
        return nd
    if isinstance(docs, list): return [_one(d) for d in docs]
    elif isinstance(docs, dict): return _one(docs)
    return docs

async def _get_client_by_token(token: str):
    if not token or token.strip()=="":
        raise HTTPException(status_code=401, detail="Missing token")
    from api.mongo import get_mongo
    m = get_mongo()
    if token.startswith("Bearer "): token=token[7:]
    client = await m.clients.find_one({"web_token": token})
    if not client:
        raise HTTPException(status_code=401, detail="Invalid token")
    exp = client.get("web_token_exp")
    if exp and exp.tzinfo is None: exp=exp.replace(tzinfo=timezone.utc)
    if exp and exp < datetime.now(timezone.utc):
        raise HTTPException(status_code=401, detail="Token expired")
    return client

class VerifyReq(BaseModel):
    code: str
    discord_id: str

@router.post("/link-code")
async def discord_link_code_generate(request: Request):
    token = request.headers.get("Authorization") or request.headers.get("X-Web-Token") or ""
    client = await _get_client_by_token(token)
    if client.get("is_demo") or client.get("block_discord"):
        raise HTTPException(status_code=403, detail="Demo accounts cannot link to Discord")
    m = get_mongo()
    # rate-limit 3 per 10min
    try:
        recent = await m.link_codes.count_documents({"ownerid": client["ownerid"], "created_at": {"$gte": datetime.now(timezone.utc) - timedelta(minutes=10)}})
        if recent >= 3:
            raise HTTPException(status_code=429, detail="Rate limited: 3 codes per 10 minutes")
    except HTTPException:
        raise
    except: pass
    try:
        await m.link_codes.delete_many({"ownerid": client["ownerid"], "expires_at": {"$lt": datetime.now(timezone.utc)}})
    except: pass
    try:
        await m.link_codes.update_many({"ownerid": client["ownerid"], "used": False}, {"$set": {"used": True, "used_at": datetime.now(timezone.utc), "invalidated_by_new": True}})
    except: pass
    code = "".join(secrets.choice(string.ascii_uppercase + string.digits) for _ in range(8))
    for _ in range(5):
        if not await m.link_codes.find_one({"code": code}):
            break
        code = "".join(secrets.choice(string.ascii_uppercase + string.digits) for _ in range(8))
    doc = {"code": code, "ownerid": client["ownerid"], "email": client.get("email"), "created_at": datetime.now(timezone.utc), "expires_at": datetime.now(timezone.utc) + timedelta(minutes=10), "used": False}
    await m.link_codes.insert_one(doc)
    try:
        await m.link_codes.create_index("expires_at", expireAfterSeconds=0)
    except: pass
    return {"success": True, "code": code, "expires_at": doc["expires_at"].isoformat(), "expires_in": "10 minutes"}

@router.post("/link-code/verify")
async def discord_link_code_verify(payload: VerifyReq):
    m = get_mongo()
    code = payload.code.strip().upper()
    if not re.match(r"^[A-Z0-9]{6,12}$", code):
        raise HTTPException(status_code=400, detail="invalid_code")
    doc = await m.link_codes.find_one({"code": code})
    if not doc:
        raise HTTPException(status_code=404, detail="invalid_code")
    if doc.get("used"):
        raise HTTPException(status_code=409, detail="already_used")
    exp = doc.get("expires_at")
    if exp and exp.tzinfo is None: exp=exp.replace(tzinfo=timezone.utc)
    if exp and exp < datetime.now(timezone.utc):
        raise HTTPException(status_code=410, detail="expired")
    client = await m.clients.find_one({"ownerid": doc["ownerid"]})
    if not client:
        raise HTTPException(status_code=404, detail="invalid_code")
    if client.get("is_demo") or client.get("block_discord"):
        raise HTTPException(status_code=403, detail="Demo accounts cannot link to Discord")
    if client.get("discord_id") and client["discord_id"] != payload.discord_id:
        raise HTTPException(status_code=409, detail="discord_id_already_linked_elsewhere")
    existing = await m.clients.find_one({"discord_id": payload.discord_id})
    if existing and str(existing["_id"]) != str(client["_id"]):
        raise HTTPException(status_code=409, detail="discord_id_already_linked_elsewhere")
    await m.clients.update_one({"_id": client["_id"]}, {"$set": {"discord_id": payload.discord_id, "linked_at": datetime.now(timezone.utc)}})
    await m.link_codes.update_one({"code": code}, {"$set": {"used": True, "used_by": payload.discord_id, "used_at": datetime.now(timezone.utc)}})
    try: await m.link_codes.delete_one({"code": code})
    except: pass
    return {"success": True, "message": f"Linked Discord {payload.discord_id} to {client.get('email')} ownerid {client['ownerid']}"}

@router.post("/unlink")
async def discord_unlink(request: Request):
    token = request.headers.get("Authorization") or request.headers.get("X-Web-Token") or ""
    client = await _get_client_by_token(token)
    if not client.get("discord_id"):
        raise HTTPException(status_code=400, detail="Not linked")
    # Thin wrapper -> shared function (Bug 3)
    from api.helpers import unlink_discord_account
    ok, msg = await unlink_discord_account(client.get("discord_id"), initiated_by="web")
    if not ok:
        raise HTTPException(status_code=400, detail=msg)
    return {"success": True, "message": msg}

@router.post("/link-code/verify-bot")
async def discord_link_code_verify_bot(payload: VerifyReq):
    # alias for bot internal call
    return await discord_link_code_verify(payload)
