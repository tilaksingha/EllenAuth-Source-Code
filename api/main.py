"""
ELLEN AUTH — FastAPI (Project Raff, MongoDB 7 + aesthetic console)
"""
from contextlib import asynccontextmanager
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from config import settings
from api.mongo import init_mongo
from api.routes import seller, customer, web_auth
from common.console import print_banner, print_panel, info, success, warn, step, GRAY, WHITE, RESET, CYAN, GREEN

@asynccontextmanager
async def lifespan(app: FastAPI):
    print_banner()
    print(f"{WHITE}  Booting API...{RESET}")
    step(1,3, "Checking environment", "ok" if settings.mongodb_uri else "...")
    step(2,3, "Connecting MongoDB 7", "...")
    await init_mongo()
    # after init, show if mongo or fallback
    if settings.is_mongo:
        step(2,3, "Connecting MongoDB 7", "ok")
        success("MongoDB 7 connected — raff_auth @ Atlas")
    else:
        step(2,3, "Connecting MongoDB 7", "fallback")
        warn("MONGODB_URI empty — using SQLite fallback (set for prod)")
    step(3,3, "Loading routes seller+customer", "ok")
    success(f"API ready at http://{settings.api_host}:{settings.api_port}  docs /docs")
    print_panel(settings.api_host, settings.api_port, settings.is_mongo, settings.discord_token)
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

app.include_router(seller.router)
app.include_router(customer.router)
app.include_router(web_auth.router)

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
    uvicorn.run("api.main:app", host=settings.api_host, port=settings.api_port, reload=True)
