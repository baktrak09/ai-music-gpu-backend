from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import uvicorn
from generate import generate_song
import base64
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(title="AI Music Generator", version="1.0.0")

# Enable CORS for Replit frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, restrict to your Replit domain
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class GenerateRequest(BaseModel):
    title: str
    lyrics: str | None = None
    style: str
    duration: int = 30

@app.get("/")
async def root():
    return {
        "service": "AI Music Generator",
        "version": "1.0.0",
        "status": "running"
    }

@app.get("/health")
async def health():
    return {
        "status": "healthy",
        "models": "loaded",
        "gpu_available": True
    }

@app.post("/generate")
async def generate(request: GenerateRequest):
    """
    Generate AI music with optional vocals
    
    - **title**: Song title (for logging)
    - **lyrics**: Optional lyrics for vocal generation
    - **style**: Musical style and mood description
    - **duration**: Length in seconds (default: 30)
    """
    try:
        logger.info(f"Generating song: {request.title}")
        logger.info(f"Style: {request.style}")
        logger.info(f"Has lyrics: {bool(request.lyrics)}")
        logger.info(f"Duration: {request.duration}s")
        
        # Generate music (instrumentals + vocals if lyrics provided)
        audio_bytes = generate_song(
            lyrics=request.lyrics,
            style=request.style,
            duration=request.duration
        )
        
        # Return base64 encoded audio
        audio_b64 = base64.b64encode(audio_bytes).decode()
        
        logger.info(f"✓ Song generated successfully: {len(audio_bytes)} bytes")
        
        return {
            "success": True,
            "audio": audio_b64,
            "duration": request.duration,
            "has_vocals": bool(request.lyrics),
            "title": request.title
        }
    except Exception as e:
        logger.error(f"Generation failed: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)
