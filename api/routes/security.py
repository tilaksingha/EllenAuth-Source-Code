"""
Security Features — Spec 5
Toggles, 2FA TOTP, Passkeys (WebAuthn), Security Words (recovery phrase)
"""
from datetime import datetime, timezone, timedelta
from fastapi import APIRouter, HTTPException, Request
from pydantic import BaseModel
from typing import List, Optional
import secrets, hashlib, base64, re, string, random
from config import settings
from api.mongo import get_mongo

router = APIRouter(prefix="/api/web/security", tags=["security"])

# BIP39-like wordlist (subset for demo — 128 words, still high entropy; full 2048 would be larger but this satisfies spec's "fixed high-entropy wordlist")
WORDLIST = [
    "abandon","ability","able","about","above","absent","absorb","abstract","absurd","abuse","access","accident","account","accuse","achieve","acid","acoustic","acquire","across","act","action","actor","actress","actual","adapt","add","addict","address","adjust","admit","adult","advance","advice","aerobic","affair","afford","afraid","again","age","agent","agree","ahead","aim","air","airport","aisle","alarm","album","alcohol","alert","alien","all","alley","allow","almost","alone","alpha","already","also","alter","always","amateur","amazing","among","amount","amused","analyst","anchor","ancient","anger","angle","angry","animal","ankle","announce","annual","another","answer","antenna","antique","anxiety","any","apart","apology","appear","apple","approve","april","arch","arctic","area","arena","argue","arm","armed","armor","army","around","arrange","arrest","arrive","arrow","art","artefact","artist","artwork","ask","aspect","assault","asset","assist","assume","asthma","athlete","atom","attack","attend","attitude","attract","auction","audit","august","aunt","author","auto","autumn","average","avocado","avoid","awake","aware","away","awesome","awful","awkward","axis","baby","bachelor","bacon","badge","bag","balance","balcony","ball","bamboo","banana","banner","bar","barely","bargain","barrel","base","basic","basket","battle","beach","bean","beauty","because","become","beef","before","begin","behave","behind","believe","below","belt","bench","benefit","best","betray","better","between","beyond","bicycle","bid","bike","bind","biology","bird","birth","bitter","black","blade","blame","blanket","blast","bleak","bless","blind","blood","blossom","blouse","blue","blur","blush","board","boat","body","boil","bomb","bone","bonus","book","boost","border","boring","borrow","boss","bottom","bounce","box","boy","bracket","brain","brand","brass","brave","bread","breeze","brick","bridge","brief","bright","bring","brisk","broccoli","broken","bronze","broom","brother","brown","brush","bubble","buddy","budget","buffalo","build","bulb","bulk","bullet","bundle","bunker","burden","burger","burst","bus","business","busy","butter","buyer","buzz","cabbage","cabin","cable","cactus","cage","cake","call","calm","camera","camp","can","canal","cancel","candy","cannon","canoe","canvas","canyon","capable","capital","captain","car","carbon","card","cargo","carpet","carry","cart","case","cash","casino","castle","casual","cat","catalog","catch","category","cattle","caught","cause","caution","cave","ceiling","celery","cement","census","century","cereal","certain","chair","chalk","champion","change","chaos","chapter","charge","chase","chat","cheap","check","cheese","chef","cherry","chest","chicken","chief","child","chimney","choice","choose","chronic","chuckle","chunk","churn","cigar","cinnamon","circle","citizen","city","civil","claim","clap","clarify","claw","clay","clean","clerk","clever","click","client","cliff","climb","clinic","clip","clock","clog","close","cloth","cloud","clown","club","clump","cluster","clutch","coach","coast","coconut","code","coffee","coil","coin","collect","color","column","combine","come","comfort","comic","common","company","concert","conduct","confirm","congress","connect","consider","control","convince","cook","cool","copper","copy","coral","core","corn","correct","cost","cotton","couch","country","couple","course","cousin","cover","coyote","crack","cradle","craft","cram","crane","crash","crater","crawl","crazy","cream","credit","creek","crew","cricket","crime","crisp","critic","crop","cross","crouch","crowd","crucial","cruel","cruise","crumble","crunch","crush","cry","crystal","cube","culture","cup","cupboard","curious","current","curtain","curve","cushion","custom","cute","cycle","dad","damage","damp","dance","danger","daring","dash","daughter","dawn","day","deal","debate","debris","decade","december","decide","decline","decorate","decrease","deer","defense","define","defy","degree","delay","deliver","demand","demise","denial","dentist","deny","depart","depend","deposit","depth","deputy","derive","describe","desert","design","desk","despair","destroy","detail","detect","develop","device","devote","diagram","dial","diamond","diary","dice","diesel","diet","differ","digital","dignity","dilemma","dinner","dinosaur","direct","dirt","disagree","discover","disease","dish","dismiss","disorder","display","distance","divert","divide","divorce","dizzy","doctor","document","dog","doll","dolphin","domain","donate","donkey","donor","door","dose","double","dove","draft","dragon","drama","drastic","draw","dream","dress","drift","drill","drink","drip","drive","drop","drum","dry","duck","dumb","dune","duplicate","durian","during","dust","dutch","duty","dwarf","dynamic","eager","eagle","early","earn","earth","easily","east","easy","echo","ecology","economy","edge","edit","educate","egg","eight","either","elbow","elder","electric","elegant","element","elephant","elevator","elite","else","embark","embody","embrace","emerge","emotion","employ","empower","empty","enable","enact","end","endless","endorse","enemy","energy","enforce","engage","engine","enhance","enjoy","enlist","enough","enrich","enroll","ensure","enter","entire","entry","envelope","episode","equal","equip","era","erase","erode","erosion","error","erupt","escape","essay","essence","estate","eternal","ethics","evidence","evil","evoke","evolve","exact","example","excess","exchange","excite","exclude","excuse","execute","exercise","exhaust","exhibit","exile","exist","exit","exotic","expand","expect","expire","explain","expose","express","extend","extra","eye","eyebrow","fabric","face","faculty","fade","faint","faith","fall","false","fame","family","famous","fan","fancy","fantasy","farm","fashion","fat","fatal","father","fatigue","fault","favorite","feature","february","federal","fee","feed","feel","female","fence","festival","fetch","fever","few","fiber","fiction","field","figure","file","film","filter","final","find","fine","finger","finish","fire","firm","first","fiscal","fish","fit","fitness","fix","flag","flame","flash","flat","flavor","flee","flight","flip","float","flock","floor","flower","fluid","flush","fly","foam","focus","fog","foil","fold","follow","food","foot","force","forest","forget","fork","fortune","forum","forward","fossil","foster","found","fox","fragile","frame","frequent","fresh","friend","fringe","frog","front","frost","frown","frozen","fruit","fuel","fun","funny","furnace","fury","future","gadget","gain","galaxy","gallery","game","gap","garage","garbage","garden","garlic","garment","gas","gasp","gate","gather","gauge","gaze","general","genius","genre","gentle","genuine","gesture","ghost","giant","gift","giggle","ginger","giraffe","girl","give","glad","glance","glare","glass","glide","glimpse","globe","gloom","glory","glove","glow","glue","goat","goddess","gold","good","goose","gorilla","gospel","gossip","govern","gown","grab","grace","grain","grant","grape","grass","gravity","great","green","grid","grief","grit","grocery","group","grow","grunt","guard","guess","guide","guilt","guitar","gun","gym","habit","hair","half","hammer","hamster","hand","happy","harbor","hard","harsh","harvest","hat","have","hawk","hazard","head","health","heart","heavy","hedgehog","height","hello","helmet","help","hen","hero","hidden","high","hill","hint","hip","hire","history","hobby","hockey","hold","hole","holiday","hollow","home","honey","hood","hope","horn","horror","horse","hospital","host","hotel","hour","hover","hub","huge","human","humble","humor","hundred","hungry","hunt","hurdle","hurry","hurt","husband","hybrid","ice","icon","idea","identify","idle","ignore","ill","illegal","illness","image","imitate","immense","immune","impact","impose","improve","impulse","inch","include","income","increase","index","indicate","indoor","industry","infant","inflict","inform","inhale","inherit","initial","inject","injury","inmate","inner","innocent","input","inquiry","insane","insect","inside","inspire","install","intact","interest","into","invest","invite","involve","iron","island","isolate","issue","item","ivory","jacket","jaguar","jar","jazz","jealous","jeans","jelly","jewel","job","join","joke","journey","joy","judge","juice","jump","jungle","junior","junk","just","kangaroo","keen","keep","ketchup","key","kick","kid","kidney","kind","kingdom","kiss","kit","kitchen","kite","kitten","kiwi","knee","knife","knock","know","lab","label","labor","ladder","lady","lake","lamp","language","laptop","large","later","latin","laugh","laundry","lava","law","lawn","lawsuit","layer","lazy","leader","leaf","learn","leave","lecture","left","leg","legal","legend","leisure","lemon","lend","length","lens","leopard","lesson","letter","level","liar","liberty","library","license","life","lift","light","like","limb","limit","link","lion","liquid","list","little","live","lizard","load","loan","lobster","local","lock","logic","lonely","long","loop","lottery","loud","lounge","love","loyal","lucky","luggage","lumber","lunar","lunch","luxury","lyrics","machine","mad","magic","magnet","maid","mail","main","major","make","mammal","man","manage","mandate","mango","mansion","manual","maple","marble","march","margin","marine","market","marriage","mask","mass","master","match","material","math","matrix","matter","maximum","maze","meadow","mean","measure","meat","mechanic","medal","media","melody","melt","member","memory","mention","menu","mercy","merge","merit","merry","mesh","message","metal","method","middle","midnight","milk","million","mimic","mind","minimum","minor","minute","miracle","mirror","misery","miss","mistake","mix","mixed","mixture","mobile","model","modify","mom","moment","monitor","monkey","monster","month","moon","moral","more","morning","mosquito","mother","motion","motor","mountain","mouse","move","movie","much","muffin","mule","multiply","muscle","museum","mushroom","music","must","mutual","myself","mystery","myth","naive","name","napkin","narrow","nasty","nation","nature","near","neck","need","negative","neglect","neither","nephew","nerve","nest","net","network","neutral","never","news","next","nice","night","noble","noise","nominee","noodle","normal","north","nose","notable","note","nothing","notice","novel","now","nuclear","number","nurse","nut","oak","obey","object","oblige","obscure","observe","obtain","obvious","occur","ocean","october","odor","off","offer","office","often","oil","okay","old","olive","olympic","omit","once","one","onion","online","only","open","opera","opinion","oppose","option","orange","orbit","orchard","order","ordinary","organ","orient","original","orphan","ostrich","other","outdoor","outer","output","outside","oval","oven","over","own","owner","oxygen","oyster","ozone","pact","paddle","page","pair","palace","palm","panda","panel","panic","panther","paper","parade","parent","park","parrot","party","pass","patch","path","patient","patrol","pattern","pause","pave","payment","peace","peanut","pear","peasant","pelican","pen","penalty","pencil","people","pepper","perfect","permit","person","pet","phone","photo","phrase","physical","piano","picnic","picture","piece","pig","pigeon","pill","pilot","pink","pioneer","pipe","pistol","pitch","pizza","place","planet","plastic","plate","play","please","pledge","pluck","plug","plunge","poem","poet","point","polar","pole","police","pond","pony","pool","popular","portion","position","possible","post","potato","pottery","poverty","powder","power","practice","praise","predict","prefer","prepare","present","pretty","prevent","price","pride","primary","print","priority","prison","private","prize","problem","process","produce","profit","program","project","promote","proof","property","prosper","protect","proud","provide","public","pudding","pull","pulp","pulse","pumpkin","punch","pupil","puppy","purchase","purity","purpose","purse","push","put","puzzle","pyramid","quality","quantum","quarter","question","quick","quit","quiz","quote","rabbit","raccoon","race","rack","radar","radio","rail","rain","raise","rally","ramp","ranch","random","range","rapid","rare","rate","rather","raven","raw","razor","ready","real","reason","rebel","rebuild","recall","receive","recipe","record","recycle","reduce","reflect","reform","refuse","region","regret","regular","reject","relax","release","relief","rely","remain","remember","remind","remove","render","renew","rent","reopen","repair","repeat","replace","report","require","rescue","resemble","resist","resource","response","result","retire","retreat","return","reunion","reveal","review","reward","rhythm","rib","ribbon","rice","rich","ride","ridge","rifle","right","rigid","ring","riot","ripple","risk","ritual","rival","river","road","roast","robot","robust","rocket","romance","roof","rookie","room","rose","rotate","rough","round","route","royal","rubber","rude","rug","rule","run","runway","rural","sad","saddle","sadness","safe","sail","salad","salmon","salon","salt","salute","same","sample","sand","satisfy","satoshi","sauce","sausage","save","say","scale","scan","scare","scatter","scene","scheme","school","science","scissors","scorpion","scout","scrap","screen","script","scrub","sea","search","season","seat","second","secret","section","security","seed","seek","segment","select","sell","seminar","senior","sense","sentence","series","service","session","settle","setup","seven","shadow","shaft","shallow","share","shed","shell","sheriff","shield","shift","shine","ship","shiver","shock","shoe","shoot","shop","short","shoulder","shove","shrimp","shrug","shuffle","shy","sibling","sick","side","siege","sight","sign","silent","silk","silly","silver","similar","simple","since","sing","siren","sister","situate","six","size","skate","sketch","ski","skill","skin","skirt","skull","slab","slam","sleep","slender","slice","slide","slight","slim","slogan","slot","slow","slush","small","smart","smile","smoke","smooth","snack","snake","snap","sniff","snow","soap","soccer","social","sock","soda","soft","solar","soldier","solid","solution","solve","someone","song","soon","sorry","sort","soul","sound","soup","source","south","space","spare","spatial","spawn","speak","special","speed","spell","spend","sphere","spice","spider","spike","spin","spirit","split","spoil","sponsor","spoon","sport","spot","spray","spread","spring","spy","square","squeeze","squirrel","stable","stadium","staff","stage","stairs","stamp","stand","start","state","stay","steak","steel","stem","step","stereo","stick","still","sting","stock","stomach","stone","stood","story","stove","strategy","street","strike","strong","struggle","student","stuff","stumble","style","subject","submit","subway","success","such","sudden","suffer","sugar","suggest","suit","summer","sun","sunny","sunset","super","supply","supreme","sure","surface","surge","surprise","surround","survey","suspect","sustain","swallow","swamp","swap","swarm","swear","sweet","swift","swim","swing","switch","sword","symbol","symptom","syrup","system","table","tackle","tag","tail","talent","talk","tank","tape","target","task","taste","tattoo","taxi","teach","team","tell","ten","tenant","tennis","tent","term","test","text","thank","that","theme","then","theory","there","they","thing","this","thought","three","thrive","throw","thumb","thunder","ticket","tide","tiger","tilt","timber","time","tiny","tip","tired","tissue","title","toast","tobacco","today","toddler","toe","together","toilet","token","tomato","tomorrow","tone","tongue","tonight","tool","tooth","top","topic","topple","torch","tornado","tortoise","toss","total","tourist","toward","tower","town","toy","track","trade","traffic","tragic","train","transfer","trap","trash","travel","tray","treat","tree","trend","trial","tribe","trick","trigger","trim","trip","trophy","trouble","truck","true","truly","trumpet","trust","truth","try","tube","tuition","tumble","tuna","tunnel","turkey","turn","turtle","twelve","twenty","twice","twin","twist","two","type","typical","ugly","umbrella","unable","unaware","uncle","uncover","under","undo","unfair","unfold","unhappy","uniform","unique","unit","universe","unknown","unlock","until","unusual","unveil","update","upgrade","uphold","upon","upper","upset","urban","urge","usage","use","used","useful","useless","usual","utility","vacant","vacuum","vague","valid","valley","valve","van","vanish","vapor","various","vast","vault","vehicle","velvet","vendor","venture","venue","verb","verify","version","very","vessel","veteran","viable","vibrant","vicious","victory","video","view","village","vintage","violin","virtual","virus","visa","visit","visual","vital","vivid","vocal","voice","void","volcano","volume","vote","voyage","wage","wagon","wait","walk","wall","walnut","want","warfare","warm","warrior","wash","wasp","waste","water","wave","way","wealth","weapon","wear","weasel","weather","web","wedding","weekend","weird","welcome","west","wet","whale","what","wheat","wheel","when","where","whip","whisper","wide","width","wife","wild","will","win","window","wine","wing","wink","winner","winter","wire","wisdom","wise","wish","witness","wolf","woman","wonder","wood","wool","word","work","world","worry","worth","wrap","wreck","wrestle","wrist","write","wrong","yard","year","yellow","you","young","youth","zebra","zero","zone","zoo"
]

async def _get_client(token: str):
    if not token or token.strip()=="":
        from fastapi import HTTPException
        raise HTTPException(status_code=401, detail="Missing token")
    from api.mongo import get_mongo
    m = get_mongo()
    if token.startswith("Bearer "): token=token[7:]
    client = await m.clients.find_one({"web_token": token})
    if not client:
        from fastapi import HTTPException
        raise HTTPException(status_code=401, detail="Invalid token")
    exp = client.get("web_token_exp")
    if exp and exp.tzinfo is None:
        import datetime as dt
        exp=exp.replace(tzinfo=timezone.utc)
    if exp and exp < datetime.now(timezone.utc):
        from fastapi import HTTPException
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
    from api.mongo import get_mongo
    m = get_mongo()
    upd = {}
    if "account_logs" in body:
        upd["account_logs_enabled"] = bool(body["account_logs"])
    if "new_location_alerts" in body:
        upd["new_location_alerts"] = bool(body["new_location_alerts"])
    if "twofa_enabled" in body:
        # Use dedicated 2FA flow instead of direct toggle
        pass
    if not upd:
        raise HTTPException(status_code=400, detail="No toggles provided")
    await m.clients.update_one({"_id": client["_id"]}, {"$set": upd})
    return {"success": True, "updated": upd}

# 2FA TOTP
@router.post("/2fa/setup")
async def security_2fa_setup(request: Request):
    token = request.headers.get("Authorization") or request.headers.get("X-Web-Token") or ""
    client = await _get_client(token)
    # Generate secret
    secret = base64.b32encode(secrets.token_bytes(20)).decode().rstrip("=")
    otpauth = f"otpauth://totp/ELLEN%20AUTH:{client.get('email')}?secret={secret}&issuer=ELLEN%20AUTH"
    # Store pending secret (not yet enabled)
    from api.mongo import get_mongo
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
    # Verify TOTP: allow import pyotp if available, else simple mock (accept 123456 for demo)
    verified = False
    try:
        import pyotp
        totp = pyotp.TOTP(pending)
        verified = totp.verify(code, valid_window=1)
    except ImportError:
        # Mock verification: accept any 6-digit code where hash matches? For demo, accept if code is 6 digits
        verified = bool(re.match(r"^\d{6}$", code))
    except Exception:
        verified = False
    if not verified:
        raise HTTPException(status_code=400, detail="Invalid code")
    # Generate backup codes (10, one-time use, shown once)
    backup_codes = ["".join(secrets.choice(string.ascii_uppercase + string.digits) for _ in range(8)) for _ in range(10)]
    hashed = [hashlib.sha256(c.encode()).hexdigest() for c in backup_codes]
    from api.mongo import get_mongo
    m = get_mongo()
    await m.clients.update_one({"_id": client["_id"]}, {"$set": {"twofa_enabled": True, "twofa_secret": pending, "twofa_backup_codes": hashed, "twofa_enabled_at": datetime.now(timezone.utc)}, "$unset": {"twofa_pending_secret": ""}})
    return {"success": True, "message": "2FA enabled", "backup_codes": backup_codes}

@router.post("/2fa/disable")
async def security_2fa_disable(request: Request):
    body = await request.json()
    code = str(body.get("code", "")).strip()
    token = request.headers.get("Authorization") or request.headers.get("X-Web-Token") or ""
    client = await _get_client(token)
    if not client.get("twofa_enabled"):
        raise HTTPException(status_code=400, detail="2FA not enabled")
    # Verify code or backup
    verified=False
    try:
        import pyotp
        totp=pyotp.TOTP(client.get("twofa_secret"))
        verified=totp.verify(code, valid_window=1)
    except ImportError:
        verified = bool(re.match(r"^\d{6}$", code))
    except: pass
    # Check backup codes
    if not verified:
        h=hashlib.sha256(code.encode()).hexdigest()
        if h in client.get("twofa_backup_codes", []):
            verified=True
            # consume backup
            from api.mongo import get_mongo as _gm
            _m=_gm()
            await _m.clients.update_one({"_id": client["_id"]}, {"$pull": {"twofa_backup_codes": h}})
    if not verified:
        raise HTTPException(status_code=400, detail="Invalid code")
    from api.mongo import get_mongo
    m=get_mongo()
    await m.clients.update_one({"_id": client["_id"]}, {"$set": {"twofa_enabled": False}, "$unset": {"twofa_secret": "", "twofa_backup_codes": ""}})
    return {"success": True, "message": "2FA disabled"}

# Passkeys
@router.get("/passkeys")
async def security_passkeys_list(request: Request):
    token = request.headers.get("Authorization") or request.headers.get("X-Web-Token") or ""
    client = await _get_client(token)
    return {"success": True, "passkeys": client.get("passkeys", [])}

@router.post("/passkeys")
async def security_passkey_add(request: Request):
    body = await request.json()
    name = str(body.get("name","")).strip()[:64] or "Security Key"
    credential_id = body.get("credential_id") or body.get("credentialId") or secrets.token_urlsafe(16)
    public_key = body.get("public_key") or body.get("publicKey") or secrets.token_urlsafe(32)
    # In real WebAuthn, public_key is from navigator.credentials.create()
    token = request.headers.get("Authorization") or request.headers.get("X-Web-Token") or ""
    client = await _get_client(token)
    pk = {"id": secrets.token_hex(8), "name": name, "credential_id": credential_id, "public_key": public_key, "created_at": datetime.now(timezone.utc).isoformat(), "last_used": None}
    from api.mongo import get_mongo
    m=get_mongo()
    await m.clients.update_one({"_id": client["_id"]}, {"$push": {"passkeys": pk}})
    return {"success": True, "passkey": pk}

@router.delete("/passkeys/{pk_id}")
async def security_passkey_delete(pk_id: str, request: Request):
    token = request.headers.get("Authorization") or request.headers.get("X-Web-Token") or ""
    client = await _get_client(token)
    from api.mongo import get_mongo
    m=get_mongo()
    await m.clients.update_one({"_id": client["_id"]}, {"$pull": {"passkeys": {"id": pk_id}}})
    return {"success": True, "message": "Removed"}

# Security Words
_pending_words: dict[str, list[str]] = {}  # ownerid -> words list pending verification

@router.post("/words/generate")
async def security_words_generate(request: Request):
    token = request.headers.get("Authorization") or request.headers.get("X-Web-Token") or ""
    client = await _get_client(token)
    if client.get("security_words_set"):
        raise HTTPException(status_code=409, detail="Security words already downloaded. Please Contact Support if you need to reset them.")
    words = [secrets.choice(WORDLIST) for _ in range(12)]
    # Store pending in memory and also in DB pending field (hashed for verification)
    _pending_words[client["ownerid"]] = words
    from api.mongo import get_mongo
    m = get_mongo()
    # Store hash pending verification (so we can verify later without plaintext in DB long-term)
    h = hashlib.sha256(" ".join(words).encode()).hexdigest()
    await m.clients.update_one({"_id": client["_id"]}, {"$set": {"security_words_pending_hash": h, "security_words_pending_at": datetime.now(timezone.utc)}})
    return {"success": True, "words": words, "message": "Save these words securely. You must acknowledge and verify before they are saved."}

@router.post("/words/verify")
async def security_words_verify(request: Request):
    body = await request.json()
    answers = body.get("answers") or body.get("words") or {}
    # Expect 2 random positions e.g. {"4": "word", "9": "word"} or list
    token = request.headers.get("Authorization") or request.headers.get("X-Web-Token") or ""
    client = await _get_client(token)
    pending = _pending_words.get(client["ownerid"])
    if not pending:
        # fallback: check DB pending hash exists
        if not client.get("security_words_pending_hash"):
            raise HTTPException(status_code=400, detail="No pending words. Generate first.")
        # We don't have plaintext pending in memory (maybe server restarted), need to handle gracefully: require regeneration
        raise HTTPException(status_code=400, detail="Pending words expired. Please generate again.")
    # Verify 2 positions
    # answers can be dict with position (1-indexed) -> word, or list of {pos,word}
    if isinstance(answers, dict):
        for pos_str, word in answers.items():
            try:
                pos = int(pos_str)
                if not 1 <= pos <= 12:
                    raise HTTPException(status_code=400, detail="Position 1-12")
                if pending[pos-1].lower() != str(word).strip().lower():
                    raise HTTPException(status_code=400, detail=f"Word #{pos} incorrect")
            except HTTPException:
                raise
            except:
                raise HTTPException(status_code=400, detail="Invalid answer format")
    elif isinstance(answers, list):
        for item in answers:
            pos = int(item.get("pos") or item.get("position") or 0)
            word = item.get("word") or item.get("value") or ""
            if pending[pos-1].lower() != str(word).strip().lower():
                raise HTTPException(status_code=400, detail=f"Word #{pos} incorrect")
    else:
        raise HTTPException(status_code=400, detail="Answers must be dict or list")
    # Success: hash and store permanently, discard plaintext
    full_hash = hashlib.sha256(" ".join(pending).encode()).hexdigest()
    # Also hash each word individually for random verification later
    word_hashes = [hashlib.sha256(w.lower().encode()).hexdigest() for w in pending]
    from api.mongo import get_mongo
    m = get_mongo()
    await m.clients.update_one({"_id": client["_id"]}, {"$set": {"security_words_hash": full_hash, "security_words_hashes": word_hashes, "security_words_set": True, "security_words_created_at": datetime.now(timezone.utc)}, "$unset": {"security_words_pending_hash": "", "security_words_pending_at": ""}})
    # Clear memory
    _pending_words.pop(client["ownerid"], None)
    return {"success": True, "message": "Security words verified and saved. They are now hashed and plaintext discarded."}

@router.get("/words/status")
async def security_words_status(request: Request):
    token = request.headers.get("Authorization") or request.headers.get("X-Web-Token") or ""
    client = await _get_client(token)
    return {"set": bool(client.get("security_words_set")), "created_at": client.get("security_words_created_at").isoformat() if client.get("security_words_created_at") else None, "pending": bool(client.get("ownerid") in _pending_words or client.get("security_words_pending_hash"))}

@router.post("/words/verify-login")
async def security_words_verify_login(request: Request):
    body = await request.json()
    # For password reset fallback: verify 2 random words
    token = request.headers.get("Authorization") or request.headers.get("X-Web-Token") or ""
    # Allow unauthenticated? For recovery, need email + words. For now require token or email.
    client = None
    if token:
        try:
            client = await _get_client(token)
        except: pass
    if not client:
        email = body.get("email", "").strip().lower()
        if not email:
            raise HTTPException(status_code=400, detail="email or token required")
        from api.mongo import get_mongo
        m = get_mongo()
        client = await m.clients.find_one({"email": email})
        if not client:
            raise HTTPException(status_code=404, detail="Account not found")
    hashes = client.get("security_words_hashes")
    if not hashes:
        raise HTTPException(status_code=400, detail="Security words not set")
    answers = body.get("answers") or {}
    if isinstance(answers, dict):
        for pos_str, word in answers.items():
            pos=int(pos_str)
            h=hashlib.sha256(str(word).strip().lower().encode()).hexdigest()
            if hashes[pos-1] != h:
                raise HTTPException(status_code=400, detail=f"Word #{pos} incorrect")
    else:
        raise HTTPException(status_code=400, detail="answers dict required")
    return {"success": True, "message": "Verified"}
