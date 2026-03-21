from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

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

app.include_router(verify_router)
