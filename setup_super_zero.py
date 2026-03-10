#!/usr/bin/env python3
"""
Super Monster Zero — Python Setup Wizard
========================================
Validates the full installation and configures all components.
Run after install_super_zero.sh for a complete health check + guided config.

Usage:
    python3 setup_super_zero.py
    python3 setup_super_zero.py --check-only
    python3 setup_super_zero.py --fix
    python3 setup_super_zero.py --mcp-config
"""

import argparse
import importlib
import json
import os
import shutil
import socket
import subprocess
import sys
from pathlib import Path
from typing import Optional

REPO_DIR = Path(__file__).parent.resolve()
ENV_FILE = REPO_DIR / ".env"
MCP_ARMY = REPO_DIR / "conf" / "super_mcp_army.json"

# ANSI colors
R = "\033[0;31m"; G = "\033[0;32m"; Y = "\033[1;33m"
C = "\033[0;36m"; B = "\033[0;34m"; BOLD = "\033[1m"; NC = "\033[0m"

def hdr(text: str) -> None:
    print(f"\n{BOLD}{B}{'═'*50}{NC}")
    print(f"{BOLD}  {text}{NC}")
    print(f"{BOLD}{B}{'═'*50}{NC}")

def ok(msg: str)   -> None: print(f"  {G}✓{NC} {msg}")
def warn(msg: str) -> None: print(f"  {Y}⚠{NC} {msg}")
def err(msg: str)  -> None: print(f"  {R}✗{NC} {msg}")
def info(msg: str) -> None: print(f"  {C}→{NC} {msg}")

# ─── Checks ──────────────────────────────────────────────────────────────────

def check_python_version() -> bool:
    v = sys.version_info
    if v >= (3, 11):
        ok(f"Python {v.major}.{v.minor}.{v.micro}")
        return True
    err(f"Python 3.11+ required, found {v.major}.{v.minor}.{v.micro}")
    return False

def check_package(name: str, import_name: Optional[str] = None, install_cmd: Optional[str] = None) -> bool:
    imp = import_name or name.replace("-", "_")
    try:
        importlib.import_module(imp)
        mod = importlib.import_module(imp)
        version = getattr(mod, "__version__", "?")
        ok(f"{name} ({version})")
        return True
    except ImportError:
        cmd = install_cmd or f"pip install {name}"
        err(f"{name} missing → fix: {cmd}")
        return False

def check_external(cmd: str, name: str) -> bool:
    if shutil.which(cmd):
        try:
            result = subprocess.run([cmd, "--version"], capture_output=True, text=True, timeout=5)
            ver = result.stdout.strip().split("\n")[0]
            ok(f"{name}: {ver}")
        except Exception:
            ok(f"{name}: found")
        return True
    warn(f"{name} not found — some MCP servers won't work")
    return False

def check_port(port: int, name: str) -> bool:
    try:
        with socket.create_connection(("localhost", port), timeout=1):
            ok(f"{name} listening on :{port}")
            return True
    except (ConnectionRefusedError, socket.timeout, OSError):
        info(f"{name} offline (:{port}) — start with docker compose or manually")
        return False

def check_env_file() -> bool:
    if ENV_FILE.exists():
        ok(f".env exists ({ENV_FILE})")
        return True
    err(f".env not found → fix: cp .env.super_zero.example .env")
    return False

def check_api_keys() -> dict[str, bool]:
    if not ENV_FILE.exists():
        return {}

    dotenv: dict[str, str] = {}
    for line in ENV_FILE.read_text().splitlines():
        line = line.strip()
        if line and not line.startswith("#") and "=" in line:
            k, _, v = line.partition("=")
            dotenv[k.strip()] = v.strip().strip('"').strip("'")

    keys = {
        "ANTHROPIC_API_KEY":   ("Claude — primary model", True),
        "OPENAI_API_KEY":      ("OpenAI — optional fallback", False),
        "GOOGLE_API_KEY":      ("Gemini — multimodal", False),
        "GITHUB_TOKEN":        ("GitHub MCP server", False),
        "BRAVE_API_KEY":       ("Brave search MCP", False),
        "EXA_API_KEY":         ("Exa semantic search MCP", False),
        "FIRECRAWL_API_KEY":   ("Firecrawl scraping MCP", False),
        "SLACK_BOT_TOKEN":     ("Slack MCP + notifications", False),
        "TELEGRAM_BOT_TOKEN":  ("Telegram notifications", False),
        "DISCORD_WEBHOOK_URL": ("Discord notifications", False),
    }

    results: dict[str, bool] = {}
    for key, (desc, required) in keys.items():
        val = dotenv.get(key, "")
        has_val = bool(val and len(val) > 5 and not val.startswith("sk-ant-...") and not val.endswith("..."))
        results[key] = has_val
        label = f"{key} ({desc})"
        if has_val:
            ok(label)
        elif required:
            err(f"{label} — REQUIRED for basic operation")
        else:
            warn(f"{label} — optional, some features disabled")

    return results

def check_mcp_config() -> bool:
    if MCP_ARMY.exists():
        try:
            data = json.loads(MCP_ARMY.read_text())
            count = len(data.get("mcpServers", {}))
            ok(f"MCP army config ({count} servers) at {MCP_ARMY.name}")
            return True
        except json.JSONDecodeError as e:
            err(f"MCP config JSON invalid: {e}")
            return False
    err(f"MCP army config not found at {MCP_ARMY}")
    return False

def check_agent_profile() -> bool:
    profile_dir = REPO_DIR / "agents" / "super_zero"
    agent_json = profile_dir / "agent.json"
    role_prompt = profile_dir / "prompts" / "agent.system.main.role.md"

    if agent_json.exists() and role_prompt.exists():
        ok("super_zero agent profile complete")
        return True
    err("super_zero profile missing — git pull or re-run installer")
    return False

def check_knowledge() -> bool:
    arch = REPO_DIR / "knowledge" / "super_zero" / "ARCHITECTURE.md"
    goals = REPO_DIR / "knowledge" / "super_zero" / "goals" / "GOTCHA_GOALS.md"
    if arch.exists() and goals.exists():
        ok("super_zero knowledge base present")
        return True
    warn("Knowledge base files missing")
    return False

def check_skills() -> bool:
    skills_dir = REPO_DIR / "skills" / "super_zero"
    expected = ["notify_all.py", "system_status.py", "agent_army_deploy.py", "voxcode_integration.py"]
    found = [f for f in expected if (skills_dir / f).exists()]
    if len(found) == len(expected):
        ok(f"All {len(found)} super_zero skills present")
        return True
    missing = set(expected) - set(found)
    warn(f"Missing skills: {missing}")
    return False

# ─── MCP Config generator ─────────────────────────────────────────────────────

def generate_agent_zero_mcp_setting() -> None:
    """Generate the A0_SET_mcp_servers value from the army config."""
    if not MCP_ARMY.exists():
        err("MCP army config not found")
        return

    raw = json.loads(MCP_ARMY.read_text())
    servers: dict = {}
    for k, v in raw.get("mcpServers", {}).items():
        if k.startswith("_"):
            continue
        clean = {sk: sv for sk, sv in v.items() if not sk.startswith("_")}
        servers[k] = clean

    clean_config = {"mcpServers": servers}
    compact = json.dumps(clean_config, separators=(",", ":"))

    print("\n" + "─" * 60)
    print(f"{BOLD}Copy this into Settings → MCP Servers in Agent Zero UI:{NC}")
    print("─" * 60)
    print(json.dumps(clean_config, indent=2))
    print("─" * 60)
    print(f"\n{C}Or add to .env:{NC}")
    print(f"A0_SET_mcp_servers='{compact}'")

# ─── Auto-fix ─────────────────────────────────────────────────────────────────

def auto_fix() -> None:
    hdr("AUTO-FIX MODE")

    # Fix .env
    if not ENV_FILE.exists():
        template = REPO_DIR / ".env.super_zero.example"
        if template.exists():
            import shutil as sh
            sh.copy(template, ENV_FILE)
            ok(f"Created .env from template")
        else:
            ENV_FILE.write_text(
                "A0_SET_agent_profile=super_zero\n"
                "A0_SET_agent_memory_subdir=super_zero\n"
                "A0_SET_agent_knowledge_subdir=super_zero\n"
                "ANTHROPIC_API_KEY=\n"
            )
            ok("Created minimal .env")

    # Fix profile setting in .env
    env_content = ENV_FILE.read_text()
    fixes = {
        "A0_SET_agent_profile": "super_zero",
        "A0_SET_agent_memory_subdir": "super_zero",
        "A0_SET_agent_knowledge_subdir": "super_zero",
        "A0_SET_tts_kokoro": "true",
        "A0_SET_memory_recall_enabled": "true",
        "A0_SET_memory_memorize_enabled": "true",
    }
    for key, val in fixes.items():
        if f"{key}=" not in env_content:
            env_content += f"\n{key}={val}"
            ok(f"Added {key}={val} to .env")
        elif f"{key}={val}" not in env_content:
            import re
            env_content = re.sub(f"^{key}=.*$", f"{key}={val}", env_content, flags=re.MULTILINE)
            ok(f"Updated {key}={val} in .env")

    ENV_FILE.write_text(env_content)
    ok(".env configuration applied")

    # Install missing packages
    missing_packages = []
    for pkg, imp in [("mcp", "mcp"), ("pydantic-ai", "pydantic_ai"), ("flask", "flask"),
                     ("openai-whisper", "whisper"), ("kokoro", "kokoro")]:
        try:
            importlib.import_module(imp)
        except ImportError:
            missing_packages.append(pkg)

    if missing_packages:
        info(f"Installing missing packages: {missing_packages}")
        subprocess.run([sys.executable, "-m", "pip", "install", "--quiet"] + missing_packages)
        ok(f"Installed: {missing_packages}")

# ─── Full report ──────────────────────────────────────────────────────────────

def full_report() -> int:
    results = []

    hdr("SYSTEM CHECKS")
    results.append(check_python_version())
    results.append(check_external("node", "Node.js"))
    results.append(check_external("npx", "npx"))
    results.append(check_external("docker", "Docker"))
    results.append(check_external("git", "git"))
    results.append(check_external("uv", "uv"))

    hdr("PYTHON PACKAGES")
    results.append(check_package("mcp"))
    results.append(check_package("pydantic-ai", "pydantic_ai"))
    results.append(check_package("flask"))
    results.append(check_package("langchain-core", "langchain_core"))
    results.append(check_package("faiss-cpu", "faiss"))
    results.append(check_package("sentence-transformers", "sentence_transformers"))
    results.append(check_package("playwright"))
    check_package("openai-whisper", "whisper")  # optional
    check_package("kokoro", "kokoro")           # optional

    hdr("SUPER ZERO FILES")
    results.append(check_env_file())
    results.append(check_agent_profile())
    results.append(check_mcp_config())
    results.append(check_knowledge())
    results.append(check_skills())

    hdr("API KEYS")
    key_results = check_api_keys()
    results.append(key_results.get("ANTHROPIC_API_KEY", False))

    hdr("RUNNING SERVICES")
    check_port(55080, "Agent Zero UI")
    check_port(8000, "ChromaDB")
    check_port(8888, "SearXNG")
    check_port(7880, "LiveKit")

    # Summary
    passed = sum(1 for r in results if r)
    total = len(results)
    pct = int(passed / total * 100)

    hdr("SUMMARY")
    if pct == 100:
        print(f"  {G}{BOLD}PERFECT — {passed}/{total} checks passed ({pct}%){NC}")
        print(f"  {G}Super Monster Zero is fully operational.{NC}")
    elif pct >= 70:
        print(f"  {Y}{BOLD}MOSTLY READY — {passed}/{total} checks passed ({pct}%){NC}")
        print(f"  {Y}Run: python3 setup_super_zero.py --fix{NC}")
    else:
        print(f"  {R}{BOLD}NEEDS ATTENTION — {passed}/{total} checks passed ({pct}%){NC}")
        print(f"  {R}Run: ./install_super_zero.sh --local{NC}")

    print()
    return 0 if pct >= 70 else 1

# ─── Main ─────────────────────────────────────────────────────────────────────

def main() -> None:
    parser = argparse.ArgumentParser(
        description="Super Monster Zero Setup Wizard",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Commands:
  (default)       Full check + report
  --fix           Auto-fix common issues
  --mcp-config    Generate MCP configuration to paste into Agent Zero
  --check-only    Exit 0 if healthy, 1 if issues found (for CI)
        """
    )
    parser.add_argument("--fix", action="store_true", help="Auto-fix common issues")
    parser.add_argument("--mcp-config", action="store_true", help="Generate MCP config")
    parser.add_argument("--check-only", action="store_true", help="Silent check, exit code only")
    args = parser.parse_args()

    print(f"\n{BOLD}{C}  Super Monster Zero — Setup Wizard{NC}\n")

    if args.fix:
        auto_fix()
        print()
        sys.exit(full_report())
    elif args.mcp_config:
        generate_agent_zero_mcp_setting()
    elif args.check_only:
        # Suppress output, just check
        import contextlib, io
        f = io.StringIO()
        with contextlib.redirect_stdout(f):
            code = full_report()
        sys.exit(code)
    else:
        code = full_report()

        print(f"\n{BOLD}Next steps:{NC}")
        if not ENV_FILE.exists():
            info("cp .env.super_zero.example .env && nano .env")
        info("python3 setup_super_zero.py --mcp-config  → get MCP config for Agent Zero UI")
        info("make start                                 → launch Agent Zero")
        info("make doctor                                → run this wizard again")
        print()
        sys.exit(code)

if __name__ == "__main__":
    main()
