"""
RAFF AUTH - FastAPI Main Application
"""
import asyncio
from contextlib import asynccontextmanager
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from config import settings
from api.database import init_db
from api.routes import seller, customer


@asynccontextmanager
async def lifespan(app: FastAPI):
    await init_db()
    print(f"[RAFF AUTH] Database initialized: {settings.database_url}")
    yield


app = FastAPI(
    title="RAFF AUTH API",
    description="Custom authentication system inspired by KeyAuth. Supports C#, C++, Python, Java, Web.",
    version="1.0.0",
    lifespan=lifespan,
)

# CORS
origins = [o.strip() for o in settings.cors_origins.split(",")] if settings.cors_origins != "*" else ["*"]
app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/", tags=["health"])
async def root():
    return {
        "name": "RAFF AUTH",
        "version": "1.0.0",
        "status": "running",
        "docs": "/docs",
        "health": "/health",
    }


@app.get("/health", tags=["health"])
async def health():
    return {"status": "ok"}


# Include routers
app.include_router(seller.router)
app.include_router(customer.router)


@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    # Log and return generic error in production
    import traceback
    traceback.print_exc()
    return JSONResponse(status_code=500, content={"success": False, "message": f"Internal error: {str(exc)}"})


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("api.main:app", host=settings.api_host, port=settings.api_port, reload=True)
