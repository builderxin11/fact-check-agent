from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from fact_checker.config import settings
from fact_checker.routes.verify import router as verify_router

app = FastAPI(
    title="Fact Checker API",
    version="0.1.0",
    description="AI-powered fact-checking backend",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_allowed_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.middleware("http")
async def verify_api_key(request: Request, call_next):
    # Skip auth if no API key is configured or for health endpoint
    if not settings.api_key or request.url.path == "/api/v1/health":
        return await call_next(request)

    # Skip preflight CORS requests
    if request.method == "OPTIONS":
        return await call_next(request)

    key = request.headers.get("x-api-key")
    if key != settings.api_key:
        return JSONResponse(status_code=403, content={"detail": "Invalid or missing API key"})

    return await call_next(request)


app.include_router(verify_router)
