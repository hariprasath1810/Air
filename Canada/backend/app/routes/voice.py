"""
Voice API Routes - Whisper-powered STT
Uses OpenAI's Whisper for speech transcription
"""
import base64
import io
import os
import tempfile
from fastapi import APIRouter, HTTPException, UploadFile, File
from fastapi.responses import StreamingResponse
from pydantic import BaseModel
from typing import Optional

# Whisper import
try:
    import whisper
    WHISPER_AVAILABLE = True
except ImportError:
    WHISPER_AVAILABLE = False

from ..config import settings

router = APIRouter(prefix="/voice", tags=["Voice"])

# Global whisper model (loaded once)
_whisper_model = None


class TranscribeResponse(BaseModel):
    """Response model for transcription"""
    success: bool
    transcript: str
    language: Optional[str] = None
    detected_language: Optional[str] = None
    error: Optional[str] = None


class SynthesizeRequest(BaseModel):
    """Request model for text-to-speech"""
    text: str
    language: str = "EN"  # EN or FR


def get_whisper_model():
    """Get or load the Whisper model (singleton pattern)"""
    global _whisper_model
    
    if not WHISPER_AVAILABLE:
        return None
    
    if _whisper_model is None:
        try:
            print("🎤 Loading Whisper model (base)... This may take a moment on first run.")
            # Use 'base' model for good balance of speed and accuracy
            # Options: tiny, base, small, medium, large
            _whisper_model = whisper.load_model("base")
            print("✅ Whisper model loaded successfully!")
        except Exception as e:
            print(f"❌ Failed to load Whisper model: {e}")
            return None
    
    return _whisper_model


@router.post("/transcribe", response_model=TranscribeResponse)
async def transcribe_audio(
    audio: UploadFile = File(...),
    language: str = "EN"
):
    """
    Transcribe audio to text using OpenAI Whisper
    
    - **audio**: Audio file (webm, wav, mp3, ogg)
    - **language**: Expected language (EN or FR)
    """
    model = get_whisper_model()
    
    if not model:
        return TranscribeResponse(
            success=False,
            transcript="",
            error="Whisper model not available. Please install openai-whisper."
        )
    
    try:
        # Read audio data
        audio_data = await audio.read()
        
        if len(audio_data) == 0:
            return TranscribeResponse(
                success=False,
                transcript="",
                error="Empty audio file received"
            )
        
        # Determine file extension
        content_type = audio.content_type or "audio/webm"
        if "webm" in content_type:
            ext = ".webm"
        elif "wav" in content_type:
            ext = ".wav"
        elif "mp3" in content_type or "mpeg" in content_type:
            ext = ".mp3"
        elif "ogg" in content_type:
            ext = ".ogg"
        else:
            ext = ".webm"  # Default
        
        # Save to temporary file (Whisper requires file path)
        with tempfile.NamedTemporaryFile(suffix=ext, delete=False) as temp_file:
            temp_file.write(audio_data)
            temp_path = temp_file.name
        
        try:
            # Set language hint for Whisper
            lang_code = "fr" if language == "FR" else "en"
            
            # Transcribe with Whisper
            print(f"🎤 Transcribing audio with Whisper (language hint: {lang_code})...")
            result = model.transcribe(
                temp_path,
                language=lang_code,
                fp16=False,  # Use FP32 for better compatibility
                verbose=False
            )
            
            transcript = result.get("text", "").strip()
            detected_lang = result.get("language", lang_code)
            
            print(f"✅ Whisper transcription: {transcript[:50]}..." if len(transcript) > 50 else f"✅ Whisper transcription: {transcript}")
            
            if not transcript:
                return TranscribeResponse(
                    success=True,
                    transcript="",
                    language=language,
                    detected_language=detected_lang,
                    error="No speech detected"
                )
            
            return TranscribeResponse(
                success=True,
                transcript=transcript,
                language=language,
                detected_language=detected_lang
            )
            
        finally:
            # Clean up temp file
            try:
                os.unlink(temp_path)
            except:
                pass
        
    except Exception as e:
        print(f"❌ Transcription error: {e}")
        import traceback
        traceback.print_exc()
        return TranscribeResponse(
            success=False,
            transcript="",
            error=f"Transcription failed: {str(e)}"
        )


@router.post("/synthesize")
async def synthesize_speech(request: SynthesizeRequest):
    """
    Convert text to speech
    
    Note: TTS uses client-side browser synthesis for reliability
    
    - **text**: Text to convert to speech
    - **language**: Language code (EN or FR)
    """
    return {
        "success": True,
        "text": request.text,
        "language": request.language,
        "voice_params": {
            "lang": "fr-CA" if request.language == "FR" else "en-CA",
            "rate": 1.0,
            "pitch": 1.0,
            "volume": 1.0
        },
        "method": "client_synthesis",
        "message": "Use browser speechSynthesis with provided parameters"
    }


@router.get("/status")
async def voice_status():
    """Check voice service status"""
    model = get_whisper_model()
    
    return {
        "whisper_available": WHISPER_AVAILABLE,
        "model_loaded": model is not None,
        "model_name": "whisper-base" if model else None,
        "stt_enabled": model is not None,
        "stt_engine": "OpenAI Whisper",
        "tts_method": "browser_synthesis",
        "supported_languages": ["EN", "FR"],
        "supported_audio_formats": ["audio/webm", "audio/wav", "audio/mp3", "audio/ogg"]
    }
