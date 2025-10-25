import torch
from audiocraft.models import MusicGen
from bark import SAMPLE_RATE as BARK_SAMPLE_RATE, generate_audio, preload_models
from scipy.io.wavfile import write as write_wav
import numpy as np
from pydub import AudioSegment
import io
import logging

logger = logging.getLogger(__name__)

# Sample rates
MUSICGEN_SR = 32000
BARK_SR = 24000
TARGET_SR = 44100

# Load models once at startup
logger.info("Loading MusicGen model...")
musicgen_model = MusicGen.get_pretrained('facebook/musicgen-small')
musicgen_model.set_generation_params(duration=30)
logger.info("✓ MusicGen loaded")

logger.info("Loading Bark model...")
preload_models()
logger.info("✓ Bark loaded")

logger.info("All models loaded successfully!")

def generate_instrumental(prompt: str, duration: int = 30) -> np.ndarray:
    """Generate instrumental music with MusicGen"""
    logger.info(f"Generating {duration}s instrumental: {prompt}")
    
    musicgen_model.set_generation_params(duration=duration)
    wav = musicgen_model.generate([prompt])
    
    # MusicGen returns [batch, channels, samples]
    # Get first batch, first channel, flatten to 1D
    waveform = wav[0, 0].cpu().numpy()
    return waveform

def generate_vocals(lyrics: str) -> np.ndarray:
    """Generate vocals from lyrics with Bark"""
    logger.info(f"Generating vocals from lyrics ({len(lyrics)} chars)")
    
    # Format lyrics for better singing
    # Bark responds to musical notation hints
    musical_lyrics = f"♪ {lyrics} ♪"
    
    audio_array = generate_audio(musical_lyrics)
    return audio_array

def mix_audio(instrumental: np.ndarray, vocals: np.ndarray, 
              inst_volume: float = 0.7, vocal_volume: float = 1.0) -> bytes:
    """Mix instrumental and vocals together with proper sample rate handling"""
    
    logger.info("Mixing instrumental + vocals")
    
    # Convert to AudioSegment with correct sample rates
    inst_bytes = io.BytesIO()
    write_wav(inst_bytes, MUSICGEN_SR, (instrumental * 32767).astype(np.int16))
    inst_bytes.seek(0)
    inst_audio = AudioSegment.from_wav(inst_bytes)
    
    vocal_bytes = io.BytesIO()
    write_wav(vocal_bytes, BARK_SR, (vocals * 32767).astype(np.int16))
    vocal_bytes.seek(0)
    vocal_audio = AudioSegment.from_wav(vocal_bytes)
    
    # Resample both to target sample rate (44.1kHz)
    inst_audio = inst_audio.set_frame_rate(TARGET_SR)
    vocal_audio = vocal_audio.set_frame_rate(TARGET_SR)
    
    # Match lengths (loop shorter track)
    if len(inst_audio) > len(vocal_audio):
        repetitions = len(inst_audio) // len(vocal_audio) + 1
        vocal_audio = vocal_audio * repetitions
        vocal_audio = vocal_audio[:len(inst_audio)]
    else:
        inst_audio = inst_audio[:len(vocal_audio)]
    
    # Adjust volumes (convert to dB reduction)
    inst_audio = inst_audio - (1 - inst_volume) * 20
    vocal_audio = vocal_audio - (1 - vocal_volume) * 20
    
    # Mix (overlay vocals on instrumental)
    mixed = inst_audio.overlay(vocal_audio)
    
    # Export to MP3
    output = io.BytesIO()
    mixed.export(output, format="mp3", bitrate="192k")
    return output.getvalue()

def generate_song(lyrics: str | None, style: str, duration: int = 30) -> bytes:
    """
    Generate complete song with optional vocals
    
    Args:
        lyrics: Optional lyrics for vocal generation
        style: Musical style and mood description
        duration: Length in seconds
    
    Returns:
        MP3 audio bytes
    """
    
    logger.info(f"Generating {duration}s song - Style: {style}")
    
    # Generate instrumental
    instrumental = generate_instrumental(style, duration)
    logger.info("✓ Instrumental generated")
    
    if lyrics:
        # Generate vocals
        vocals = generate_vocals(lyrics)
        logger.info("✓ Vocals generated")
        
        # Mix both (instrumental is already 1D array of samples)
        audio_bytes = mix_audio(instrumental, vocals)
        logger.info("✓ Mixed instrumental + vocals")
    else:
        # Instrumental only - use correct sample rate
        output = io.BytesIO()
        inst_audio = AudioSegment(
            (instrumental * 32767).astype(np.int16).tobytes(),
            frame_rate=MUSICGEN_SR,
            sample_width=2,
            channels=1
        )
        inst_audio.export(output, format="mp3", bitrate="192k")
        audio_bytes = output.getvalue()
        logger.info("✓ Instrumental only")
    
    return audio_bytes
