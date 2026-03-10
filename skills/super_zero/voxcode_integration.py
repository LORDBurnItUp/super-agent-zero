"""
Super Monster Zero Skill: Voxcode Integration
Source: openclaw/voxcode + agents(livekit)

Integrates Voxcode voice coding assistant and LiveKit real-time voice
into Super Monster Zero's capability set.

Capabilities:
- Check Voxcode status and start/stop it
- Transcribe audio to text (Whisper STT)
- Convert text to speech (Kokoro TTS)
- LiveKit session management
"""

import subprocess
import socket
import json
import os
from typing import Optional


VOXCODE_PORT = int(os.getenv("VOXCODE_PORT", "8765"))
LIVEKIT_URL = os.getenv("LIVEKIT_URL", "ws://localhost:7880")


def get_voxcode_status() -> str:
    """
    Check Voxcode voice coding assistant status.

    Returns:
        JSON with Voxcode health and configuration
    """
    status = {
        "voxcode_port": VOXCODE_PORT,
        "livekit_url": LIVEKIT_URL,
    }

    # Check if Voxcode is listening
    try:
        with socket.create_connection(("localhost", VOXCODE_PORT), timeout=1):
            status["voxcode_running"] = True
    except (ConnectionRefusedError, socket.timeout, OSError):
        status["voxcode_running"] = False

    # Check LiveKit
    try:
        import websockets
        status["livekit_available"] = True
    except ImportError:
        status["livekit_available"] = False

    # Check voice dependencies
    try:
        import whisper
        status["whisper_stt"] = True
    except ImportError:
        status["whisper_stt"] = False

    try:
        import kokoro
        status["kokoro_tts"] = True
    except ImportError:
        status["kokoro_tts"] = False

    status["voice_ready"] = status.get("whisper_stt") or status.get("kokoro_tts")
    status["overall"] = "ready" if status["voice_ready"] else "voice_deps_missing"

    return json.dumps(status, indent=2)


def transcribe_audio(audio_file_path: str, language: str = "en") -> str:
    """
    Transcribe an audio file using Whisper STT.

    Args:
        audio_file_path: Path to the audio file (wav, mp3, m4a, etc.)
        language: Language code (default: "en")

    Returns:
        JSON with transcription result
    """
    try:
        import whisper

        model_size = os.getenv("STT_MODEL_SIZE", "base")
        model = whisper.load_model(model_size)
        result = model.transcribe(audio_file_path, language=language)

        return json.dumps({
            "status": "ok",
            "text": result["text"].strip(),
            "language": result.get("language", language),
            "model": model_size,
        })

    except ImportError:
        return json.dumps({
            "status": "error",
            "error": "whisper not installed. Run: pip install openai-whisper"
        })
    except Exception as e:
        return json.dumps({"status": "error", "error": str(e)})


def speak_text(text: str, output_file: Optional[str] = None) -> str:
    """
    Convert text to speech using Kokoro TTS.

    Args:
        text: Text to convert to speech
        output_file: Optional output file path (default: /tmp/super_zero_speech.wav)

    Returns:
        JSON with TTS result and output path
    """
    output_path = output_file or "/tmp/super_zero_speech.wav"

    try:
        from kokoro import KPipeline
        import soundfile as sf
        import numpy as np

        pipeline = KPipeline(lang_code="a")
        audio_chunks = []

        for _, _, audio in pipeline(text, voice="af_heart", speed=1.0):
            audio_chunks.append(audio)

        if audio_chunks:
            full_audio = np.concatenate(audio_chunks)
            sf.write(output_path, full_audio, 24000)
            return json.dumps({
                "status": "ok",
                "output": output_path,
                "text_length": len(text),
                "engine": "kokoro"
            })

        return json.dumps({"status": "error", "error": "No audio generated"})

    except ImportError:
        return json.dumps({
            "status": "error",
            "error": "kokoro not installed. Run: pip install kokoro soundfile"
        })
    except Exception as e:
        return json.dumps({"status": "error", "error": str(e)})


def start_voxcode(workdir: Optional[str] = None) -> str:
    """
    Start the Voxcode voice coding assistant.

    Args:
        workdir: Working directory for Voxcode (defaults to current dir)

    Returns:
        JSON with start result
    """
    voxcode_dir = os.path.join(
        os.path.dirname(__file__),
        "../../..", "openclaw", "voxcode"
    )
    voxcode_dir = os.path.abspath(voxcode_dir)

    if not os.path.isdir(voxcode_dir):
        return json.dumps({
            "status": "error",
            "error": f"Voxcode directory not found at {voxcode_dir}",
            "hint": "Ensure openclaw repo is available alongside agent-zero"
        })

    try:
        proc = subprocess.Popen(
            ["python", "-m", "voxcode", "--port", str(VOXCODE_PORT)],
            cwd=workdir or voxcode_dir,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
        return json.dumps({
            "status": "started",
            "pid": proc.pid,
            "port": VOXCODE_PORT,
            "url": f"ws://localhost:{VOXCODE_PORT}"
        })
    except FileNotFoundError:
        return json.dumps({
            "status": "error",
            "error": "Python not found or voxcode module missing"
        })
    except Exception as e:
        return json.dumps({"status": "error", "error": str(e)})
