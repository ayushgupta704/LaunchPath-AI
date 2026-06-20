from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from backend.api import routes

app = FastAPI(
    title="Builder Compass AI API",
    description="API for the AI Hackathon Copilot",
    version="1.0.0"
)

import os

# Enable CORS for the Streamlit frontend
allowed_origins_raw = os.getenv("ALLOWED_ORIGINS", "*")
allowed_origins = [origin.strip() for origin in allowed_origins_raw.split(",") if origin.strip()]

app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(routes.router)

@app.get("/")
def read_root():
    return {"message": "Welcome to the Builder Compass AI API"}

@app.get("/healthz")
def health_check():
    return {"status": "healthy"}
