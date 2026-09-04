"""
RAFF AUTH — FastAPI (rewritten from scratch)
Spec: app name, ownerid, secret, version.
Inspiration: KeyAuth type=init/license — here REST with same validation.
"""
from contextlib import asynccontextmanager
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from config import settings
from api.mongo import init_mongo
from api.routes import seller, customer

@asynccontextmanager
async def lifespan(app: FastAPI):
    await init_mongo()
    print(f"[RAFF AUTH] Mongo {'enabled' if settings.is_mongo else 'SQLite fallback'} | Bot {settings.discord_token[:8]}... | v2.1")
    yield

app = FastAPI(title="RAFF AUTH API", description="Self-hosted KeyAuth alternative — Discord-managed. Application: name/ownerid/secret/version. Key: RAFF-XXXX...", version="2.0.0", lifespan=lifespan)

origins = [o.strip() for o in settings.cors_origins.split(",")] if settings.cors_origins != "*" else ["*"]
app.add_middleware(CORSMiddleware, allow_origins=origins, allow_credentials=True, allow_methods=["*"], allow_headers=["*"])

@app.get("/", tags=["health"])
async def root(): return {"name": "RAFF AUTH", "version": "2.0.0", "bot_id": "1545410426588897401", "docs": "/docs", "spec": "app(name, ownerid, secret, version) + key(RAFF-XXXX)"}

@app.get("/health", tags=["health"])
async def health(): return {"status": "ok"}

app.include_router(seller.router)
app.include_router(customer.router)

@app.exception_handler(Exception)
async def global_handler(request: Request, exc: Exception):
    import traceback; traceback.print_exc()
    return JSONResponse(status_code=500, content={"success": False, "message": str(exc)})

if __name__ == "__main__":
    import uvicorn; uvicorn.run("api.main:app", host=settings.api_host, port=settings.api_port, reload=True)
