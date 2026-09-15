"""
ELLEN AUTH — FastAPI (Project Raff, MongoDB 7 + aesthetic console)
"""
from contextlib import asynccontextmanager
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from config import settings
from api.mongo import init_mongo
from api.routes import seller, customer, web_auth, discord_link, owner, security, demo
from common.console import print_banner, print_panel, print_hosting_diagnostics, hosting as log_hosting, info, success, warn, step, GRAY, WHITE, RESET, CYAN, GREEN, BRAND_NEON
import os

@asynccontextmanager
async def lifespan(app: FastAPI):
    print_banner()
    # Hosting-aware header
    if settings.is_hosting:
        log_hosting(f"Hosting detected: {settings.hosting_node} • {settings.external_host}:{settings.external_port} (SERVER_PORT) — bind {settings.bind_display}")
        if settings.api_host != settings.effective_api_host:
            warn(f"API_HOST corrected {settings.api_host} → {settings.effective_api_host} (Errno 99 prevention)")
        print_hosting_diagnostics()
    print(f"{WHITE}  Booting API...{RESET}  {GRAY}[{settings.environment}] {settings.bind_display} → {settings.external_display} {'☁ hosting' if settings.is_hosting else 'local'}{RESET}")
    step(1,4, "Checking environment", "ok" if settings.mongodb_uri else "warn")
    if settings.is_hosting:
        success(f"Hosting env: {settings.hosting_node} • {settings.external_host}:{settings.external_port} via SERVER_PORT={os.getenv('SERVER_PORT', settings.effective_api_port)}  → bind {settings.bind_display}")
    step(2,4, "Connecting MongoDB 7", "...")
    try:
        await init_mongo()
    except Exception as e:
        step(2,4, "Connecting MongoDB 7", "fail")
        warn(f"Mongo init error: {e}")
        raise
    # after init, show if mongo or fallback
    if settings.is_mongo:
        step(2,4, "Connecting MongoDB 7", "ok")
        success("MongoDB 7 connected — raff_auth @ Atlas")
    else:
        step(2,4, "Connecting MongoDB 7", "fallback")
        warn("MONGODB_URI empty — using SQLite fallback (set for prod)")
    step(3,4, "Loading routes seller+customer", "ok")
    step(4,4, "Demo accounts (7-day rotate)", "...")
    # Ensure demo accounts exist on boot (non-blocking)
    try:
        from api.routes.demo import ensure_demo_accounts
        await ensure_demo_accounts()
        step(4,4, "Demo accounts (7-day rotate)", "ok")
        success("Demo accounts ready (rotate every 7 days)")
    except Exception as e:
        step(4,4, "Demo accounts (7-day rotate)", "fail")
        warn(f"Demo accounts init failed: {e}")
    # Stunning ready line with both internal & external
    if settings.is_hosting:
        success(f"API ready → bind http://{settings.bind_display}  •  public http://{settings.external_display}/docs  (node {settings.hosting_node} ☁)")
        log_hosting(f"External docs: {settings.external_url}/docs  |  health {settings.external_url}/health")
    else:
        success(f"API ready at http://{settings.bind_display}  docs /docs")
    print_panel(settings.effective_api_host, settings.effective_api_port, settings.is_mongo, settings.discord_token)
    # --- Bug 1 debug: print real route table to verify POST /api/discord/link-code ---
    try:
        from common.console import info as _info
        _info("Route table:")
        def _all_routes():
            collected = []
            for r in app.routes:
                if hasattr(r, "original_router"):
                    orig = getattr(r, "original_router", None)
                    if orig and hasattr(orig, "routes"):
                        for sub in orig.routes:
                            collected.append(sub)
                    else:
                        collected.append(r)
                else:
                    collected.append(r)
            # Also include app.router.routes that may be resolved differently
            try:
                for r in app.router.routes:
                    if hasattr(r, "original_router"):
                        orig = getattr(r, "original_router", None)
                        if orig and hasattr(orig, "routes"):
                            for sub in orig.routes:
                                if sub not in collected:
                                    collected.append(sub)
                    else:
                        if r not in collected:
                            collected.append(r)
            except: pass
            return collected
        all_r = _all_routes()
        for r in all_r:
            try:
                path = getattr(r, "path", str(r))
                methods = getattr(r, "methods", None)
                if methods:
                    _info(f"  {','.join(sorted(methods))} {path}")
                else:
                    _info(f"  {path}")
            except: pass
        # Verify canonical
        has = any(getattr(r, "path", "") == "/api/discord/link-code" and "POST" in (getattr(r, "methods", set()) or []) for r in all_r)
        if has:
            success("Verified: POST /api/discord/link-code is registered")
        else:
            warn("Missing: POST /api/discord/link-code NOT in route table — check prefix/include_router")
        # Ensure duplicate removed
        has_old = any(getattr(r, "path", "") == "/api/web/link-code/generate" for r in all_r)
        if has_old:
            warn("Duplicate still present: /api/web/link-code/generate should be removed (kept canonical /api/discord/link-code)")
        else:
            _info("Verified duplicate removed: /api/web/link-code/generate gone, only canonical remains")
    except Exception as e:
        warn(f"Route table log failed: {e}")
    yield
    info("API shutdown")

app = FastAPI(title="ELLEN AUTH API", description="Project Raff — Self-hosted EllenAuth via Discord — MongoDB 7. App: name/ownerid(secret 64)/version + Key RAFF-XXXX + HWID SID", version="2.3.0", lifespan=lifespan)

if settings.cors_origins.strip() == "*":
    origins = ["*"]
    allow_credentials = False
else:
    origins = [o.strip() for o in settings.cors_origins.split(",") if o.strip()]
    allow_credentials = True
app.add_middleware(CORSMiddleware, allow_origins=origins, allow_credentials=allow_credentials, allow_methods=["*"], allow_headers=["*"])

@app.get("/", tags=["health"])
async def root(): return {"name": "ELLEN AUTH", "project": "Project Raff", "version": "2.3.0", "bot_id": "1545410426588897401", "docs": "/docs", "mongo": settings.is_mongo}

@app.get("/health", tags=["health"])
async def health(): return {"status": "ok", "mongo": settings.is_mongo}

@app.get("/debug/routes", tags=["debug"])
async def debug_routes():
    # Collect effective routes including included routers
    collected = []
    for r in app.routes:
        if hasattr(r, "original_router"):
            orig = getattr(r, "original_router", None)
            if orig and hasattr(orig, "routes"):
                for sub in orig.routes:
                    collected.append(sub)
            else:
                collected.append(r)
        else:
            collected.append(r)
    out = []
    for r in collected:
        path = getattr(r, "path", str(r))
        methods = list(getattr(r, "methods", []) or [])
        out.append({"path": path, "methods": methods, "name": getattr(r, "name", "")})
    return {"routes": out, "count": len(out)}

app.include_router(seller.router)
app.include_router(customer.router)
app.include_router(web_auth.router)
app.include_router(discord_link.router)
app.include_router(owner.router)
app.include_router(security.router)
app.include_router(demo.router)

@app.exception_handler(Exception)
async def global_handler(request: Request, exc: Exception):
    import traceback
    # Handle FastAPI HTTPException separately (let it pass)
    from fastapi import HTTPException
    if isinstance(exc, HTTPException):
        raise exc
    traceback.print_exc()
    from common.console import error
    error(f"Unhandled: {exc}")
    msg = str(exc)
    # Sanitize duplicate key errors for user friendliness
    low = msg.lower()
    if "e11000" in low or "duplicate key" in low:
        if "discord_id" in low:
            msg = "Duplicate Discord link: this Discord or email is already registered. If you signed up via website, use /connect to link. Otherwise try a different email."
        elif "email" in low:
            msg = "Email already registered. Please sign in instead."
        elif "ownerid" in low or "owner_id" in low:
            msg = "OwnerID collision, please retry."
        else:
            msg = "Duplicate entry. This record already exists."
        return JSONResponse(status_code=409, content={"success": False, "message": msg, "detail": msg})
    # Hide raw mongo errors in production
    if "pymongo" in low or "motor" in low or "collection:" in low:
        msg = "Server error. Please try again or contact support."
    return JSONResponse(status_code=500, content={"success": False, "message": msg})

if __name__ == "__main__":
    import uvicorn
    print_banner()
    # Hosting-aware reload run
    h = settings.effective_api_host
    p = settings.effective_api_port
    if settings.is_hosting:
        log_hosting(f"Reload → {h}:{p}  public {settings.external_display}")
    uvicorn.run("api.main:app", host=h, port=p, reload=True)
