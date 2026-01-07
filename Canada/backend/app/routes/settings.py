"""
Settings API Routes
Manage application settings including API keys
"""
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import Optional
import os
from pathlib import Path

from ..config import settings

router = APIRouter(prefix="/settings", tags=["Settings"])


class APIKeyRequest(BaseModel):
    google_api_key: str


class SettingsResponse(BaseModel):
    has_api_key: bool
    gemini_model: str
    app_version: str


@router.get("/", response_model=SettingsResponse)
async def get_settings():
    """
    Get current settings status
    """
    return SettingsResponse(
        has_api_key=bool(settings.google_api_key and settings.google_api_key != "your_google_api_key_here"),
        gemini_model=settings.gemini_model,
        app_version=settings.app_version
    )


@router.post("/api-key")
async def set_api_key(request: APIKeyRequest):
    """
    Set the Google API key
    
    Note: In production, this should be properly secured
    """
    try:
        # Update environment variable
        os.environ["GOOGLE_API_KEY"] = request.google_api_key
        
        # Also write to .env file for persistence
        env_path = Path(__file__).parent.parent.parent / ".env"
        
        env_content = ""
        if env_path.exists():
            with open(env_path, "r") as f:
                lines = f.readlines()
                for line in lines:
                    if not line.startswith("GOOGLE_API_KEY="):
                        env_content += line
        
        env_content += f"GOOGLE_API_KEY={request.google_api_key}\n"
        
        with open(env_path, "w") as f:
            f.write(env_content)
        
        # Update settings
        settings.google_api_key = request.google_api_key
        
        return {"message": "API key updated successfully", "success": True}
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/health")
async def health_check():
    """
    Health check endpoint
    """
    return {
        "status": "healthy",
        "app_name": settings.app_name,
        "version": settings.app_version,
        "environment": settings.app_env
    }
