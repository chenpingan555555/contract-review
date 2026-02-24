from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
from contextlib import asynccontextmanager
import os
from pathlib import Path
from dotenv import load_dotenv

env_path = Path(__file__).parent / ".env"
load_dotenv(env_path)

from router import review
from services.parser import parse_contract

@asynccontextmanager
async def lifespan(app: FastAPI):
    os.makedirs("uploads", exist_ok=True)
    os.makedirs("reports", exist_ok=True)
    yield

app = FastAPI(
    title="合同审查智能体API",
    description="信息化项目合同审查智能体 - 廉政风险排查",
    version="1.0.0",
    lifespan=lifespan
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(review.router, prefix="/api", tags=["合同审查"])

@app.get("/")
async def root():
    return {"message": "合同审查智能体API", "version": "1.0.0"}

@app.get("/health")
async def health():
    return {"status": "ok"}
