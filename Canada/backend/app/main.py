"""
Air Canada HR AI Assistant - FastAPI Backend
Main application entry point
"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager

from .config import settings
from .routes import chat, absence, advisor, audit, settings as settings_routes, voice


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan management"""
    # Startup
    print(f"🛫 Starting {settings.app_name} v{settings.app_version}")
    print(f"   Environment: {settings.app_env}")
    print(f"   Gemini Model: {settings.gemini_model}")
    
    if not settings.google_api_key or settings.google_api_key == "your_google_api_key_here":
        print("   ⚠️  Google API Key not configured - running in demo mode")
    else:
        print("   ✓ Google API Key configured")
    
    yield
    
    # Shutdown
    print(f"🛬 Shutting down {settings.app_name}")


# Create FastAPI application
app = FastAPI(
    title=settings.app_name,
    description="""
    ## Air Canada HR AI Assistant API
    
    An AI-powered HR assistant for automating absence reporting and other HR interactions.
    
    ### Features
    - 🤖 AI-powered chat for absence reporting
    - 📋 Policy validation and auto-approval
    - 👥 Human escalation for complex cases
    - 📊 Comprehensive audit logging
    - 🌐 Bilingual support (English & French)
    
    ### API Sections
    - **Chat**: Start sessions and process messages
    - **Absence**: Direct absence reporting
    - **Advisor**: Human advisor console
    - **Audit**: Compliance and logging
    - **Settings**: Application configuration
    """,
    version=settings.app_version,
    lifespan=lifespan
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(chat.router)
app.include_router(absence.router)
app.include_router(advisor.router)
app.include_router(audit.router)
app.include_router(settings_routes.router)
app.include_router(voice.router)


@app.get("/", tags=["Root"])
async def root():
    """Root endpoint - API information"""
    return {
        "name": settings.app_name,
        "version": settings.app_version,
        "status": "operational",
        "docs": "/docs",
        "redoc": "/redoc"
    }


@app.get("/health", tags=["Health"])
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "app": settings.app_name,
        "version": settings.app_version,
        "environment": settings.app_env
    }
