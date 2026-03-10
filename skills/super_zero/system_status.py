"""
Super Monster Zero Skill: Full System Status
Source: openclaw/a0proj/skills/openclaw_status.py + expanded

Checks the health of all Super Monster Zero subsystems:
- Agent Zero core
- MCP server connections
- Memory/ChromaDB
- Voice stack (Whisper + Kokoro)
- Voxcode / OpenClaw NextJS cluster
- Notification channels

Returns a comprehensive JSON health report.
"""

import subprocess
import socket
import json
import os
import sys
import importlib


def check_system_status() -> str:
    """
    Full Super Monster Zero health check.

    Returns:
        JSON string with status of all subsystems
    """
    report = {
        "agent_zero": _check_agent_zero(),
        "memory": _check_memory(),
        "mcp_servers": _check_mcp_config(),
        "voice": _check_voice_stack(),
        "openclaw_cluster": _check_openclaw_cluster(),
        "notification_channels": _check_notifications(),
        "llm_providers": _check_llm_providers(),
    }

    # Count healthy subsystems
    healthy = sum(1 for v in report.values() if isinstance(v, dict) and v.get("status") == "ok")
    total = len(report)
    report["_summary"] = {
        "healthy": healthy,
        "total": total,
        "overall": "OPERATIONAL" if healthy >= total * 0.7 else "DEGRADED"
    }

    return json.dumps(report, indent=2)


def _check_agent_zero() -> dict:
    try:
        import agent
        return {"status": "ok", "version": "super_monster_zero"}
    except ImportError as e:
        return {"status": "error", "error": str(e)}


def _check_memory() -> dict:
    try:
        import faiss
        return {"status": "ok", "backend": "faiss"}
    except ImportError:
        pass
    try:
        import chromadb
        return {"status": "ok", "backend": "chromadb"}
    except ImportError:
        return {"status": "unavailable", "note": "no vector DB installed"}


def _check_mcp_config() -> dict:
    mcp_file = os.path.join(os.path.dirname(__file__), "../../usr/super_mcp_army.json")
    try:
        with open(os.path.abspath(mcp_file)) as f:
            config = json.load(f)
        servers = list(config.get("mcpServers", {}).keys())
        return {"status": "ok", "servers_configured": len(servers), "servers": servers}
    except Exception as e:
        return {"status": "error", "error": str(e)}


def _check_voice_stack() -> dict:
    whisper_ok = False
    kokoro_ok = False

    try:
        import whisper
        whisper_ok = True
    except ImportError:
        pass

    try:
        import kokoro
        kokoro_ok = True
    except ImportError:
        pass

    return {
        "status": "ok" if whisper_ok or kokoro_ok else "unavailable",
        "whisper_stt": whisper_ok,
        "kokoro_tts": kokoro_ok
    }


def _check_openclaw_cluster() -> dict:
    ports = {
        "nextjs_dashboard": 3000,
        "agent_zero_ui": 55080,
        "voxcode": 8765,
    }

    results = {}
    for name, port in ports.items():
        try:
            with socket.create_connection(("localhost", port), timeout=1):
                results[name] = "listening"
        except (ConnectionRefusedError, socket.timeout, OSError):
            results[name] = "offline"

    any_live = any(v == "listening" for v in results.values())
    return {"status": "ok" if any_live else "offline", "ports": results}


def _check_notifications() -> dict:
    channels = {
        "slack": bool(os.getenv("SLACK_WEBHOOK_URL") or os.getenv("SLACK_BOT_TOKEN")),
        "telegram": bool(os.getenv("TELEGRAM_BOT_TOKEN") and os.getenv("TELEGRAM_CHAT_ID")),
        "discord": bool(os.getenv("DISCORD_WEBHOOK_URL")),
    }
    configured = [k for k, v in channels.items() if v]
    return {
        "status": "ok" if configured else "none_configured",
        "configured": configured,
        "missing": [k for k, v in channels.items() if not v]
    }


def _check_llm_providers() -> dict:
    env_keys = {
        "anthropic": "ANTHROPIC_API_KEY",
        "openai": "OPENAI_API_KEY",
        "google_gemini": "GOOGLE_API_KEY",
        "openrouter": "OPENROUTER_API_KEY",
        "deepseek": "DEEPSEEK_API_KEY",
        "exa": "EXA_API_KEY",
        "brave": "BRAVE_API_KEY",
    }
    available = {k: bool(os.getenv(v)) for k, v in env_keys.items()}
    return {
        "status": "ok" if any(available.values()) else "no_keys",
        "providers": available
    }
