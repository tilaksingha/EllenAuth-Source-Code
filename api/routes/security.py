"""
Security Features — Spec 5 & MFA Account Recovery
Toggles, 2FA TOTP (pure RFC 6238), Passkeys (WebAuthn), Security Words (recovery phrase),
and Multi-Factor Account Recovery (Forgot Password).
"""
from datetime import datetime, timezone, timedelta
from fastapi import APIRouter, HTTPException, Request
import secrets, hashlib, base64, re, string, random, struct, time
from config import settings
from api.mongo import get_mongo
from common.crypto import hash_password, verify_password

router = APIRouter(prefix="/api/web/security", tags=["security"])

# ---------- RFC 6238 TOTP Engine (pyotp preferred, pure HMAC-SHA1 fallback) ----------
def generate_totp_code(secret_b32: str, time_step: int = 30, for_time: int | None = None) -> str:
    # Try pyotp first for standards compliance
    try:
        import pyotp  # type: ignore
        totp = pyotp.TOTP(secret_b32.strip().replace(" ", ""), digits=6, interval=time_step, digest=hashlib.sha1)  # type: ignore
        at = int(for_time) if for_time is not None else None
        return totp.at(at) if at is not None else totp.now()  # type: ignore
    except Exception:
        pass
    # Pure fallback: HMAC-SHA1 RFC 6238
    if for_time is None:
        for_time = int(time.time())
    counter = int(for_time // time_step)
    secret_cleaned = secret_b32.strip().upper().replace(" ", "")
    padding_needed = (8 - len(secret_cleaned) % 8) % 8
    secret_cleaned += "=" * padding_needed
    key = base64.b32decode(secret_cleaned, casefold=True)
    msg = struct.pack(">Q", counter)
    import hmac
    h = hmac.new(key, msg, hashlib.sha1).digest()
    o = h[19] & 15
    code_int = struct.unpack(">I", h[o:o+4])[0] & 0x7fffffff
    return str(code_int % 1000000).zfill(6)

def verify_totp(secret_b32: str, code: str, valid_window: int = 1) -> bool:
    if not code or len(code.strip()) != 6 or not code.strip().isdigit():
        return False
    target = code.strip()
    # Try pyotp verify first (handles window)
    try:
        import pyotp  # type: ignore
        totp = pyotp.TOTP(secret_b32.strip().replace(" ", ""), digits=6, interval=30, digest=hashlib.sha1)  # type: ignore
        now = int(time.time())
        for offset in range(-valid_window, valid_window + 1):
            if totp.verify(target, for_time=now + offset*30, valid_window=0):  # type: ignore
                return True
        # pyotp tried, not matched -> fall through to pure check (still return False if not matched)
        # But we already tried pyotp window, so if not found, continue to pure as secondary
    except Exception:
        pass
    now = int(time.time())
    for offset in range(-valid_window, valid_window + 1):
        t = now + (offset * 30)
        try:
            if generate_totp_code(secret_b32, for_time=t) == target:
                return True
        except Exception:
            continue
    return False

# BIP39-like wordlist (subset of 700+ high-entropy words)
WORDLIST = [
    "abandon","ability","able","about","above","absent","absorb","abstract","absurd","abuse","access","accident","account","accuse","achieve","acid","acoustic","acquire","across","act","action","actor","actress","actual","adapt","add","addict","address","adjust","admit","adult","advance","advice","aerobic","affair","afford","afraid","again","age","agent","agree","ahead","aim","air","airport","aisle","alarm","album","alcohol","alert","alien","all","alley","allow","almost","alone","alpha","already","also","alter","always","amateur","amazing","among","amount","amused","analyst","anchor","ancient","anger","angle","angry","animal","ankle","announce","annual","another","answer","antenna","antique","anxiety","any","apart","apology","appear","apple","approve","april","arch","arctic","area","arena","argue","arm","armed","armor","army","around","arrange","arrest","arrive","arrow","art","artefact","artist","artwork","ask","aspect","assault","asset","assist","assume","asthma","athlete","atom","attack","attend","attitude","attract","auction","audit","august","aunt","author","auto","autumn","average","avocado","avoid","awake","aware","away","awesome","awful","awkward","axis","baby","bachelor","bacon","badge","bag","balance","balcony","ball","bamboo","banana","banner","bar","barely","bargain","barrel","base","basic","basket","battle","beach","bean","beauty","because","become","beef","before","begin","behave","behind","believe","below","belt","bench","benefit","best","betray","better","between","beyond","bicycle","bid","bike","bind","biology","bird","birth","bitter","black","blade","blame","blanket","blast","bleak","bless","blind","blood","blossom","blouse","blue","blur","blush","board","boat","body","boil","bomb","bone","bonus","book","boost","border","boring","borrow","boss","bottom","bounce","box","boy","bracket","brain","brand","brass","brave","bread","breeze","brick","bridge","brief","bright","bring","brisk","broccoli","broken","bronze","broom","brother","brown","brush","bubble","buddy","budget","buffalo","build","bulb","bulk","bullet","bundle","bunker","burden","burger","burst","bus","business","busy","butter","buyer","buzz","cabbage","cabin","cable","cactus","cage","cake","call","calm","camera","camp","can","canal","cancel","candy","cannon","canoe","canvas","canyon","capable","capital","captain","car","carbon","card","cargo","carpet","carry","cart","case","cash","casino","castle","casual","cat","catalog","catch","category","cattle","caught","cause","caution","cave","ceiling","celery","cement","census","century","cereal","certain","chair","chalk","champion","change","chaos","chapter","charge","chase","chat","cheap","check","cheese","chef","cherry","chest","chicken","chief","child","chimney","choice","choose","chronic","chuckle","chunk","churn","cigar","cinnamon","circle","citizen","city","civil","claim","clap","clarify","claw","clay","clean","clerk","clever","click","client","cliff","climb","clinic","clip","clock","clog","close","cloth","cloud","clown","club","clump","cluster","clutch","coach","coast","coconut","code","coffee","coil","coin","collect","color","column","combine","come","comfort","comic","common","company","concert","conduct","confirm","congress","connect","consider","control","convince","cook","cool","copper","copy","coral","core","corn","correct","cost","cotton","couch","country","couple","course","cousin","cover","coyote","crack","cradle","craft","cram","crane","crash","crater","crawl","crazy","cream","credit","creek","crew","cricket","crime","crisp","critic","crop","cross","crouch","crowd","crucial","cruel","cruise","crumble","crunch","crush","cry","crystal","cube","culture","cup","cupboard","curious","current","curtain","curve","cushion","custom","cute","cycle","dad","damage","damp","dance","danger","daring","dash","daughter","dawn","day","deal","debate","debris","decade","december","decide","decline","decorate","decrease","deer","defense","define","defy","degree","delay","deliver","demand","demise","denial","dentist","deny","depart","depend","deposit","depth","deputy","derive","describe","desert","design","desk","despair","destroy","detail","detect","develop","device","devote","diagram","dial","diamond","diary","dice","diesel","diet","differ","digital","dignity","dilemma","dinner","dinosaur","direct","dirt","disagree","discover","disease","dish","dismiss","disorder","display","distance","divert","divide","divorce","dizzy","doctor","document","dog","doll","dolphin","domain","donate","donkey","donor","door","dose","double","dove","draft","dragon","drama","drastic","draw","dream","dress","drift","drill","drink","drop","drum","dry","duck","dumb","dune","duplicate","durian","during","dust","dutch","duty","dwarf","dynamic","eager","eagle","early","earn","earth","easily","east","easy","echo","ecology","economy","edge","edit","educate","egg","eight","either","elbow","elder","electric","elegant","element","elephant","elevator","elite","else","embark","embody","embrace","emerge","emotion","employ","empower","empty","enable","enact","end","endless","endorse","enemy","energy","enforce","engage","engine","enhance","enjoy","enlist","enough","enrich","enroll","ensure","enter","entire","entry","envelope","episode","equal","equip","era","erase","erode","erosion","error","erupt","escape","essay","essence","estate","eternal","ethics","evidence","evil","evoke","evolve","exact","example","excess","exchange","excite","exclude","excuse","execute","exercise","exhaust","exhibit","exile","exist","exit","exotic","expand","expect","expire","explain","expose","express","extend","extra","eye","eyebrow","fabric","face","faculty","fade","faint","faith","fall","false","fame","family","famous","fan","fancy","fantasy","farm","fashion","fat","fatal","father","fatigue","fault","favorite","feature","february","federal","fee","feed","feel","female","fence","festival","fetch","fever","few","fiber","fiction","field","figure","file","film","filter","final","find","fine","finger","finish","fire","firm","first","fiscal","fish","fit","fitness","fix","flag","flame","flash","flat","flavor","flee","flight","flip","float","flock","floor","flower","fluid","flush","fly","foam","focus","fog","foil","fold","follow","food","foot","force","forest","forget","fork","fortune","forum","forward","fossil","foster","found","fox","fragile","frame","frequent","fresh","friend","fringe","frog","front","frost","frown","frozen","fruit","fuel","fun","funny","furnace","fury","future","gadget","gain","galaxy","gallery","game","gap","garage","garbage","garden","garlic","garment","gas","gasp","gate","gather","gauge","gaze","general","genius","genre","gentle","genuine","gesture","ghost","giant","gift","giggle","ginger","giraffe","girl","give","glad","glance","glare","glass","glide","glimpse","globe","gloom","glory","glove","glow","glue","goat","goddess","gold","good","goose","gorilla","gospel","gossip","govern","gown","grab","grace","grain","grant","grape","grass","gravity","great","green","grid","grief","grit","grocery","group","grow","grunt","guard","guess","guide","guilt","guitar","gun","gym","habit","hair","half","hammer","hamster","hand","happy","harbor","hard","harsh","harvest","hat","have","hawk","hazard","head","health","heart","heavy","hedgehog","height","hello","helmet","help","hen","hero","hidden","high","hill","hint","hip","hire","history","hobby","hockey","hold","hole","holiday","hollow","home","honey","hood","hope","horn","horror","horse","hospital","host","hotel","hour","hover","hub","huge","human","humble","humor","hundred","hungry","hunt","hurdle","hurry","hurt","husband","hybrid","ice","icon","idea","identify","idle","ignore","ill","illegal","illness","image","imitate","immense","immune","impact","impose","improve","impulse","inch","include","income","increase","index","indicate","indoor","industry","infant","inflict","inform","inhale","inherit","initial","inject","injury","inmate","inner","innocent","input","inquiry","insane","insect","inside","inspire","install","intact","interest","into","invest","invite","involve","iron","island","isolate","issue","item","ivory","jacket","jaguar","jar","jazz","jealous","jeans","jelly","jewel","job","join","joke","journey","joy","judge","juice","jump","jungle","junior","junk","just","kangaroo","keen","keep","ketchup","key","kick","kid","kidney","kind","kingdom","kiss","kit","kitchen","kite","kitten","kiwi","knee","knife","knock","know","lab","label","labor","ladder","lady","lake","lamp","language","laptop","large","later","latin","laugh","laundry","lava","law","lawn","lawsuit","layer","lazy","leader","leaf","learn","leave","lecture","left","leg","legal","legend","leisure","lemon","lend","length","lens","leopard","lesson","letter","level","liar","liberty","library","license","life","lift","light","like","limb","limit","link","lion","liquid","list","little","live","lizard","load","loan","lobster","local","lock","logic","lonely","long","loop","lottery","loud","lounge","love","loyal","lucky","luggage","lumber","lunar","lunch","luxury","lyrics"
]

async def _get_client(token: str):
    if not token or token.strip() == "":
        raise HTTPException(status_code=401, detail="Missing token")
    m = get_mongo()
    if token.startswith("Bearer "):
        token = token[7:]
    client = await m.clients.find_one({"web_token": token})
    if not client:
        raise HTTPException(status_code=401, detail="Invalid token")
    exp = client.get("web_token_exp")
    if exp and exp.tzinfo is None:
        exp = exp.replace(tzinfo=timezone.utc)
    if exp and exp < datetime.now(timezone.utc):
        raise HTTPException(status_code=401, detail="Token expired")
    return client

@router.get("/status")
async def security_status(request: Request):
    token = request.headers.get("Authorization") or request.headers.get("X-Web-Token") or ""
    client = await _get_client(token)
    return {
        "account_logs": client.get("account_logs_enabled", True),
        "new_location_alerts": client.get("new_location_alerts", False),
        "twofa_enabled": bool(client.get("twofa_enabled")),
        "twofa_has_secret": bool(client.get("twofa_secret")),
        "passkeys_count": len(client.get("passkeys", [])),
        "passkeys": client.get("passkeys", []),
        "security_words_set": bool(client.get("security_words_set")),
        "security_words_created_at": client.get("security_words_created_at").isoformat() if client.get("security_words_created_at") else None,
    }

@router.post("/toggles")
async def security_toggles(request: Request):
    body = await request.json()
    token = request.headers.get("Authorization") or request.headers.get("X-Web-Token") or ""
    client = await _get_client(token)
    m = get_mongo()
    upd = {}
    if "account_logs" in body:
        upd["account_logs_enabled"] = bool(body["account_logs"])
    if "new_location_alerts" in body:
        upd["new_location_alerts"] = bool(body["new_location_alerts"])
    if not upd:
        raise HTTPException(status_code=400, detail="No toggles provided")
    await m.clients.update_one({"_id": client["_id"]}, {"$set": upd})
    return {"success": True, "updated": upd}

# ---------- 2FA TOTP (RFC 6238) ----------
@router.post("/2fa/setup")
async def security_2fa_setup(request: Request):
    token = request.headers.get("Authorization") or request.headers.get("X-Web-Token") or ""
    client = await _get_client(token)
    secret = base64.b32encode(secrets.token_bytes(20)).decode().rstrip("=")
    email = client.get("email") or client.get("ownerid") or "user"
    otpauth = f"otpauth://totp/ELLEN%20AUTH:{email}?secret={secret}&issuer=ELLEN%20AUTH&algorithm=SHA1&digits=6&period=30"
    m = get_mongo()
    await m.clients.update_one({"_id": client["_id"]}, {"$set": {"twofa_pending_secret": secret}})
    return {"success": True, "secret": secret, "otpauth_url": otpauth, "qr_text": otpauth}

@router.post("/2fa/verify")
async def security_2fa_verify(request: Request):
    body = await request.json()
    code = str(body.get("code", "")).strip()
    token = request.headers.get("Authorization") or request.headers.get("X-Web-Token") or ""
    client = await _get_client(token)
    pending = client.get("twofa_pending_secret")
    if not pending:
        raise HTTPException(status_code=400, detail="No pending 2FA setup. Call /2fa/setup first.")
    
    if not verify_totp(pending, code, valid_window=1):
        raise HTTPException(status_code=400, detail="Invalid 6-digit TOTP code")
    
    backup_codes = ["".join(secrets.choice(string.ascii_uppercase + string.digits) for _ in range(8)) for _ in range(10)]
    hashed = [hashlib.sha256(c.encode()).hexdigest() for c in backup_codes]
    m = get_mongo()
    await m.clients.update_one(
        {"_id": client["_id"]},
        {
            "$set": {
                "twofa_enabled": True,
                "twofa_secret": pending,
                "twofa_backup_codes": hashed,
                "twofa_enabled_at": datetime.now(timezone.utc)
            },
            "$unset": {"twofa_pending_secret": ""}
        }
    )
    return {"success": True, "message": "2FA enabled successfully", "backup_codes": backup_codes}

@router.post("/2fa/disable")
async def security_2fa_disable(request: Request):
    body = await request.json()
    code = str(body.get("code", "")).strip()
    token = request.headers.get("Authorization") or request.headers.get("X-Web-Token") or ""
    client = await _get_client(token)
    if not client.get("twofa_enabled"):
        raise HTTPException(status_code=400, detail="2FA is not enabled")
    
    verified = verify_totp(client.get("twofa_secret", ""), code, valid_window=1)
    if not verified:
        h = hashlib.sha256(code.encode()).hexdigest()
        if h in client.get("twofa_backup_codes", []):
            verified = True
            m = get_mongo()
            await m.clients.update_one({"_id": client["_id"]}, {"$pull": {"twofa_backup_codes": h}})
    
    if not verified:
        raise HTTPException(status_code=400, detail="Invalid 2FA code or backup code")
    
    m = get_mongo()
    await m.clients.update_one(
        {"_id": client["_id"]},
        {"$set": {"twofa_enabled": False}, "$unset": {"twofa_secret": "", "twofa_backup_codes": ""}}
    )
    return {"success": True, "message": "2FA disabled"}

# ---------- Passkeys (WebAuthn) ----------
@router.get("/passkeys")
async def security_passkeys_list(request: Request):
    token = request.headers.get("Authorization") or request.headers.get("X-Web-Token") or ""
    client = await _get_client(token)
    return {"success": True, "passkeys": client.get("passkeys", [])}

@router.post("/passkeys")
async def security_passkey_add(request: Request):
    body = await request.json()
    name = str(body.get("name", "")).strip()[:64] or "Security Key"
    credential_id = body.get("credential_id") or body.get("credentialId") or secrets.token_urlsafe(16)
    public_key = body.get("public_key") or body.get("publicKey") or secrets.token_urlsafe(32)
    token = request.headers.get("Authorization") or request.headers.get("X-Web-Token") or ""
    client = await _get_client(token)
    pk = {
        "id": secrets.token_hex(8),
        "name": name,
        "credential_id": credential_id,
        "public_key": public_key,
        "created_at": datetime.now(timezone.utc).isoformat(),
        "last_used": None
    }
    m = get_mongo()
    await m.clients.update_one({"_id": client["_id"]}, {"$push": {"passkeys": pk}})
    return {"success": True, "passkey": pk}

@router.delete("/passkeys/{pk_id}")
async def security_passkey_delete(pk_id: str, request: Request):
    token = request.headers.get("Authorization") or request.headers.get("X-Web-Token") or ""
    client = await _get_client(token)
    m = get_mongo()
    await m.clients.update_one({"_id": client["_id"]}, {"$pull": {"passkeys": {"id": pk_id}}})
    return {"success": True, "message": "Removed"}

# ---------- Security Words ----------
_pending_words: dict[str, list[str]] = {}

@router.post("/words/generate")
async def security_words_generate(request: Request):
    token = request.headers.get("Authorization") or request.headers.get("X-Web-Token") or ""
    client = await _get_client(token)
    if client.get("security_words_set"):
        raise HTTPException(status_code=409, detail="Security words already set. Contact support if you need a reset.")
    words = [secrets.choice(WORDLIST) for _ in range(12)]
    _pending_words[client["ownerid"]] = words
    m = get_mongo()
    h = hashlib.sha256(" ".join(words).encode()).hexdigest()
    await m.clients.update_one(
        {"_id": client["_id"]},
        {"$set": {"security_words_pending_hash": h, "security_words_pending_at": datetime.now(timezone.utc)}}
    )
    return {"success": True, "words": words, "message": "Save these words securely. You must confirm 2 words to activate."}

@router.post("/words/verify")
async def security_words_verify(request: Request):
    body = await request.json()
    answers = body.get("answers") or body.get("words") or {}
    token = request.headers.get("Authorization") or request.headers.get("X-Web-Token") or ""
    client = await _get_client(token)
    pending = _pending_words.get(client["ownerid"])
    if not pending:
        if not client.get("security_words_pending_hash"):
            raise HTTPException(status_code=400, detail="No pending words. Please generate first.")
        raise HTTPException(status_code=400, detail="Pending session expired. Please regenerate words.")
    
    if isinstance(answers, dict):
        for pos_str, word in answers.items():
            pos = int(pos_str)
            if not 1 <= pos <= 12:
                raise HTTPException(status_code=400, detail="Position must be 1-12")
            if pending[pos-1].lower() != str(word).strip().lower():
                raise HTTPException(status_code=400, detail=f"Word #{pos} is incorrect")
    elif isinstance(answers, list):
        for item in answers:
            pos = int(item.get("pos") or item.get("position") or 0)
            word = item.get("word") or item.get("value") or ""
            if pending[pos-1].lower() != str(word).strip().lower():
                raise HTTPException(status_code=400, detail=f"Word #{pos} is incorrect")
    else:
        raise HTTPException(status_code=400, detail="Answers must be dict or list")
    
    full_hash = hashlib.sha256(" ".join(pending).encode()).hexdigest()
    word_hashes = [hashlib.sha256(w.lower().encode()).hexdigest() for w in pending]
    m = get_mongo()
    await m.clients.update_one(
        {"_id": client["_id"]},
        {
            "$set": {
                "security_words_hash": full_hash,
                "security_words_hashes": word_hashes,
                "security_words_set": True,
                "security_words_created_at": datetime.now(timezone.utc)
            },
            "$unset": {"security_words_pending_hash": "", "security_words_pending_at": ""}
        }
    )
    _pending_words.pop(client["ownerid"], None)
    return {"success": True, "message": "Security words verified and saved."}

@router.get("/words/status")
async def security_words_status(request: Request):
    token = request.headers.get("Authorization") or request.headers.get("X-Web-Token") or ""
    client = await _get_client(token)
    return {
        "set": bool(client.get("security_words_set")),
        "created_at": client.get("security_words_created_at").isoformat() if client.get("security_words_created_at") else None,
        "pending": bool(client.get("ownerid") in _pending_words or client.get("security_words_pending_hash"))
    }

# ---------- Multi-Factor Account Recovery (Forgot Password) ----------
_recovery_challenges: dict[str, dict] = {}  # challenge_id -> {client_id, positions, created_at}
_reset_tickets: dict[str, dict] = {}  # ticket -> {client_id, exp}

def _hash_answer(a: str) -> str:
    return hashlib.sha256(a.strip().lower().encode()).hexdigest()

@router.post("/recovery/lookup")
async def recovery_lookup(request: Request):
    """Step 1: Check available recovery factors for an email or ownerid."""
    body = await request.json()
    identifier = str(body.get("identifier") or body.get("email") or body.get("ownerid") or "").strip().lower()
    if not identifier:
        raise HTTPException(status_code=400, detail="Email or OwnerID required")
    
    m = get_mongo()
    client = await m.clients.find_one({"$or": [{"email": identifier}, {"ownerid": identifier.upper()}, {"discord_id": identifier}]})
    if not client:
        raise HTTPException(status_code=404, detail="No registered account found with that identifier")
    
    has_words = bool(client.get("security_words_set") and client.get("security_words_hashes"))
    has_2fa = bool(client.get("twofa_enabled") and client.get("twofa_secret"))
    has_passkeys = bool(client.get("passkeys") and len(client.get("passkeys")) > 0)
    has_questions = bool(client.get("security_questions") and len(client.get("security_questions")) > 0)
    has_code = bool(client.get("security_code_hash"))
    
    # Pick 2 random positions for words challenge (1-12)
    positions = sorted(random.sample(range(1, 13), 2)) if has_words else []
    
    challenge_id = secrets.token_urlsafe(24)
    _recovery_challenges[challenge_id] = {
        "client_id": str(client["_id"]),
        "positions": positions,
        "created_at": datetime.now(timezone.utc)
    }
    
    # Extract question texts (without hashes)
    questions_list = [q.get("q") for q in client.get("security_questions", []) if isinstance(q, dict) and q.get("q")]
    
    return {
        "success": True,
        "challenge_id": challenge_id,
        "factors": {
            "has_words": has_words,
            "has_2fa": has_2fa,
            "has_passkeys": has_passkeys,
            "has_questions": has_questions,
            "has_security_code": has_code,
        },
        "word_positions": positions if has_words else None,
        "security_questions": questions_list if has_questions else [],
    }

@router.post("/recovery/verify")
async def recovery_verify(request: Request):
    """Step 2: Verify a chosen factor and issue a reset ticket."""
    body = await request.json()
    challenge_id = str(body.get("challenge_id", "")).strip()
    method = str(body.get("method", "")).strip().lower()
    
    challenge = _recovery_challenges.get(challenge_id)
    if not challenge:
        raise HTTPException(status_code=400, detail="Invalid or expired recovery challenge. Please restart recovery.")
    
    from bson import ObjectId
    m = get_mongo()
    try:
        client = await m.clients.find_one({"_id": ObjectId(challenge["client_id"])})
    except:
        client = await m.clients.find_one({"_id": challenge["client_id"]})
    if not client:
        raise HTTPException(status_code=404, detail="Account not found")
    
    verified = False
    
    if method == "words":
        answers = body.get("answers") or {}
        hashes = client.get("security_words_hashes")
        if not hashes or len(hashes) < 12:
            raise HTTPException(status_code=400, detail="Security words not configured on this account")
        req_positions = challenge["positions"]
        for pos in req_positions:
            val = answers.get(str(pos)) or answers.get(pos)
            if not val or hashlib.sha256(str(val).strip().lower().encode()).hexdigest() != hashes[pos-1]:
                raise HTTPException(status_code=400, detail=f"Word #{pos} is incorrect")
        verified = True
        
    elif method == "2fa":
        code = str(body.get("code", "")).strip()
        secret = client.get("twofa_secret")
        if not secret:
            raise HTTPException(status_code=400, detail="2FA is not enabled on this account")
        if verify_totp(secret, code, valid_window=1):
            verified = True
        else:
            # Check backup code
            h = hashlib.sha256(code.encode()).hexdigest()
            if h in client.get("twofa_backup_codes", []):
                verified = True
                await m.clients.update_one({"_id": client["_id"]}, {"$pull": {"twofa_backup_codes": h}})
            else:
                raise HTTPException(status_code=400, detail="Invalid 6-digit TOTP code")
                
    elif method == "questions":
        answers = body.get("answers") or []
        client_qas = client.get("security_questions") or []
        if len(answers) != len(client_qas) or len(client_qas) < 4:
            raise HTTPException(status_code=400, detail="Please answer all security questions")
        for i, (given, stored) in enumerate(zip(answers, client_qas)):
            if _hash_answer(str(given)) != stored.get("a_hash"):
                raise HTTPException(status_code=400, detail=f"Answer {i+1} is incorrect")
        verified = True
        
    elif method == "security_code":
        code = str(body.get("security_code", "")).strip()
        sec_hash = client.get("security_code_hash")
        if not sec_hash or not verify_password(code, sec_hash):
            raise HTTPException(status_code=400, detail="Invalid security code")
        verified = True
        
    else:
        raise HTTPException(status_code=400, detail=f"Unsupported recovery method '{method}'")
    
    if not verified:
        raise HTTPException(status_code=400, detail="Verification failed")
    
    # Generate single-use reset ticket valid for 15 minutes
    reset_ticket = secrets.token_urlsafe(32)
    _reset_tickets[reset_ticket] = {
        "client_id": str(client["_id"]),
        "exp": datetime.now(timezone.utc) + timedelta(minutes=15)
    }
    _recovery_challenges.pop(challenge_id, None)
    
    return {"success": True, "reset_ticket": reset_ticket, "message": "Factor verified successfully"}

@router.post("/recovery/reset")
async def recovery_reset(request: Request):
    """Step 3: Reset password using verified ticket."""
    body = await request.json()
    reset_ticket = str(body.get("reset_ticket", "")).strip()
    new_password = str(body.get("new_password", "")).strip()
    
    if not reset_ticket or not new_password:
        raise HTTPException(status_code=400, detail="reset_ticket and new_password required")
    if len(new_password) < 6 or len(new_password) > 128:
        raise HTTPException(status_code=400, detail="Password must be between 6 and 128 characters")
    
    ticket_data = _reset_tickets.get(reset_ticket)
    if not ticket_data:
        raise HTTPException(status_code=400, detail="Invalid or expired reset ticket. Please start recovery again.")
    if ticket_data["exp"] < datetime.now(timezone.utc):
        _reset_tickets.pop(reset_ticket, None)
        raise HTTPException(status_code=400, detail="Reset ticket expired")
    
    from bson import ObjectId
    m = get_mongo()
    try:
        client = await m.clients.find_one({"_id": ObjectId(ticket_data["client_id"])})
    except:
        client = await m.clients.find_one({"_id": ticket_data["client_id"]})
    if not client:
        raise HTTPException(status_code=404, detail="Account not found")
    
    new_hash = hash_password(new_password)
    # Update password and cycle web token
    new_web_token = secrets.token_urlsafe(32)
    await m.clients.update_one(
        {"_id": client["_id"]},
        {
            "$set": {
                "password_hash": new_hash,
                "web_token": new_web_token,
                "web_token_exp": datetime.now(timezone.utc) + timedelta(days=7),
                "password_updated_at": datetime.now(timezone.utc)
            }
        }
    )
    _reset_tickets.pop(reset_ticket, None)
    return {"success": True, "message": "Password reset successfully. You can now sign in."}
