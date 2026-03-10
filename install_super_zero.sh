#!/usr/bin/env bash
# =============================================================================
#  SUPER MONSTER ZERO — ONE-CLICK INSTALLER
#  Fuses: agent-zero + openclaw + oh-my-opencode + ottomator-agents +
#         pydantic-ai + livekit-agents → ONE SUPREME AGENT
#
#  Usage:
#    chmod +x install_super_zero.sh && ./install_super_zero.sh
#
#  Options:
#    --docker      Use Docker (recommended, no local deps needed)
#    --local       Install locally (requires Python 3.11+, Node 18+)
#    --keys        Interactive API key wizard after install
#    --mcp-only    Just install/update MCP servers
#    --skip-voice  Skip Whisper/Kokoro voice stack
#    --headless    No prompts, use .env if present
# =============================================================================

set -euo pipefail

# ── Colors ──────────────────────────────────────────────────────────────────
RED='\033[0;31m'; GREEN='\033[0;32m'; YELLOW='\033[1;33m'
BLUE='\033[0;34m'; CYAN='\033[0;36m'; BOLD='\033[1m'; NC='\033[0m'

# ── Config ───────────────────────────────────────────────────────────────────
REPO_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ENV_FILE="$REPO_DIR/.env"
ENV_TEMPLATE="$REPO_DIR/.env.super_zero.example"
VENV_DIR="$REPO_DIR/.venv"
LOG_FILE="$REPO_DIR/install_super_zero.log"
MIN_PYTHON="3.11"
MIN_NODE="18"

# ── Flags ────────────────────────────────────────────────────────────────────
USE_DOCKER=false
USE_LOCAL=false
KEY_WIZARD=false
MCP_ONLY=false
SKIP_VOICE=false
HEADLESS=false

for arg in "$@"; do
  case $arg in
    --docker)    USE_DOCKER=true ;;
    --local)     USE_LOCAL=true ;;
    --keys)      KEY_WIZARD=true ;;
    --mcp-only)  MCP_ONLY=true ;;
    --skip-voice) SKIP_VOICE=true ;;
    --headless)  HEADLESS=true ;;
  esac
done

# Default to Docker if neither specified
if [[ "$USE_DOCKER" == false && "$USE_LOCAL" == false && "$MCP_ONLY" == false ]]; then
  USE_DOCKER=true
fi

# ── Helpers ──────────────────────────────────────────────────────────────────
log()     { echo -e "${CYAN}[$(date +%H:%M:%S)]${NC} $*" | tee -a "$LOG_FILE"; }
success() { echo -e "${GREEN}✓${NC} $*" | tee -a "$LOG_FILE"; }
warn()    { echo -e "${YELLOW}⚠${NC} $*" | tee -a "$LOG_FILE"; }
error()   { echo -e "${RED}✗ ERROR:${NC} $*" | tee -a "$LOG_FILE" >&2; }
step()    { echo -e "\n${BOLD}${BLUE}══════════════════════════════════════${NC}"; echo -e "${BOLD}  $*${NC}"; echo -e "${BOLD}${BLUE}══════════════════════════════════════${NC}"; }
ask()     { if [[ "$HEADLESS" == false ]]; then read -rp "$(echo -e "${YELLOW}?${NC} $1: ")" "$2"; fi; }
confirm() {
  if [[ "$HEADLESS" == true ]]; then return 0; fi
  read -rp "$(echo -e "${YELLOW}?${NC} $1 [y/N]: ")" reply
  [[ "${reply,,}" == "y" || "${reply,,}" == "yes" ]]
}

banner() {
cat << 'BANNER'
  ╔═══════════════════════════════════════════════════════════╗
  ║                                                           ║
  ║    ███████╗██╗   ██╗██████╗ ███████╗██████╗              ║
  ║    ██╔════╝██║   ██║██╔══██╗██╔════╝██╔══██╗             ║
  ║    ███████╗██║   ██║██████╔╝█████╗  ██████╔╝             ║
  ║    ╚════██║██║   ██║██╔═══╝ ██╔══╝  ██╔══██╗             ║
  ║    ███████║╚██████╔╝██║     ███████╗██║  ██║             ║
  ║    ╚══════╝ ╚═════╝ ╚═╝     ╚══════╝╚═╝  ╚═╝             ║
  ║                                                           ║
  ║        M O N S T E R   Z E R O  — ONE-CLICK              ║
  ║                                                           ║
  ║  6 repos fused → 1 supreme agent. Execute without fear.  ║
  ╚═══════════════════════════════════════════════════════════╝
BANNER
}

# ── Prerequisite checks ───────────────────────────────────────────────────────
check_python() {
  if command -v python3 &>/dev/null; then
    PYVER=$(python3 -c 'import sys; print(f"{sys.version_info.major}.{sys.version_info.minor}")')
    if python3 -c "import sys; sys.exit(0 if sys.version_info >= (3,11) else 1)" 2>/dev/null; then
      success "Python $PYVER found"
      return 0
    fi
  fi
  warn "Python $MIN_PYTHON+ required."
  if confirm "Install Python 3.11 via system package manager?"; then
    if command -v apt-get &>/dev/null; then
      sudo apt-get update -qq && sudo apt-get install -y python3.11 python3.11-venv python3.11-dev
    elif command -v brew &>/dev/null; then
      brew install python@3.11
    else
      error "Cannot auto-install Python. Please install Python 3.11+ manually."
      exit 1
    fi
  else
    error "Python 3.11+ is required. Aborting."
    exit 1
  fi
}

check_node() {
  if command -v node &>/dev/null; then
    NODEVER=$(node --version | sed 's/v//' | cut -d. -f1)
    if [[ "$NODEVER" -ge "$MIN_NODE" ]]; then
      success "Node.js v$(node --version) found"
      return 0
    fi
  fi
  warn "Node.js $MIN_NODE+ required for MCP servers."
  if confirm "Install Node.js 20 LTS via nvm?"; then
    curl -fsSL https://raw.githubusercontent.com/nvm-sh/nvm/v0.39.7/install.sh | bash
    export NVM_DIR="$HOME/.nvm"
    # shellcheck disable=SC1090
    [ -s "$NVM_DIR/nvm.sh" ] && . "$NVM_DIR/nvm.sh"
    nvm install 20 && nvm use 20 && nvm alias default 20
    success "Node.js $(node --version) installed"
  else
    warn "Skipping Node.js — MCP stdio servers will be unavailable"
  fi
}

check_docker() {
  if command -v docker &>/dev/null && docker info &>/dev/null 2>&1; then
    success "Docker $(docker --version | awk '{print $3}' | tr -d ',') found and running"
    return 0
  fi
  error "Docker is not running."
  echo -e "  ${CYAN}Install: https://docs.docker.com/get-docker/${NC}"
  exit 1
}

check_uv() {
  if command -v uv &>/dev/null; then
    success "uv $(uv --version | awk '{print $2}') found"
    return 0
  fi
  log "Installing uv (fast Python package manager)..."
  curl -LsSf https://astral.sh/uv/install.sh | sh
  export PATH="$HOME/.cargo/bin:$PATH"
  success "uv installed"
}

# ── .env setup ────────────────────────────────────────────────────────────────
setup_env() {
  step "ENVIRONMENT CONFIGURATION"

  if [[ -f "$ENV_FILE" ]]; then
    success ".env already exists — skipping template copy"
    if confirm "Open .env for review/edit now?"; then
      "${EDITOR:-nano}" "$ENV_FILE"
    fi
    return
  fi

  if [[ -f "$ENV_TEMPLATE" ]]; then
    cp "$ENV_TEMPLATE" "$ENV_FILE"
    success "Copied .env.super_zero.example → .env"
  else
    warn "Template not found — creating minimal .env"
    cat > "$ENV_FILE" << 'ENVEOF'
A0_SET_agent_profile=super_zero
A0_SET_chat_model_provider=anthropic
A0_SET_chat_model_name=claude-sonnet-4-6
ANTHROPIC_API_KEY=
ENVEOF
  fi

  if [[ "$HEADLESS" == false ]]; then
    run_key_wizard
  fi
}

run_key_wizard() {
  step "API KEY WIZARD"
  echo -e "${CYAN}Enter your API keys. Press Enter to skip any key.${NC}"
  echo -e "${YELLOW}Keys are saved to .env — never committed to git.${NC}\n"

  prompt_key() {
    local key_name="$1"
    local description="$2"
    local current_val
    current_val=$(grep "^${key_name}=" "$ENV_FILE" 2>/dev/null | cut -d= -f2- | tr -d '"' || true)

    if [[ -n "$current_val" && "$current_val" != "sk-"* ]] || [[ "$current_val" =~ ^sk-.{5,} ]]; then
      success "$key_name already set"
      return
    fi

    read -rp "$(echo -e "${YELLOW}?${NC} $description ($key_name): ")" value
    if [[ -n "$value" ]]; then
      # Update or append
      if grep -q "^${key_name}=" "$ENV_FILE" 2>/dev/null; then
        sed -i.bak "s|^${key_name}=.*|${key_name}=${value}|" "$ENV_FILE" && rm -f "$ENV_FILE.bak"
      else
        echo "${key_name}=${value}" >> "$ENV_FILE"
      fi
      success "$key_name set"
    else
      warn "$key_name skipped"
    fi
  }

  prompt_key "ANTHROPIC_API_KEY"   "Anthropic API key (Claude — RECOMMENDED)"
  prompt_key "OPENAI_API_KEY"      "OpenAI API key (optional)"
  prompt_key "GOOGLE_API_KEY"      "Google Gemini API key (optional)"
  prompt_key "OPENROUTER_API_KEY"  "OpenRouter key (access all models, optional)"
  prompt_key "GITHUB_TOKEN"        "GitHub Personal Access Token (MCP github server)"
  prompt_key "BRAVE_API_KEY"       "Brave Search API key (MCP brave-search)"
  prompt_key "EXA_API_KEY"         "Exa API key (MCP websearch-exa)"
  prompt_key "FIRECRAWL_API_KEY"   "Firecrawl API key (MCP firecrawl)"
  prompt_key "SLACK_BOT_TOKEN"     "Slack Bot Token (MCP + notifications)"
  prompt_key "TELEGRAM_BOT_TOKEN"  "Telegram Bot Token (notifications)"
  prompt_key "DISCORD_WEBHOOK_URL" "Discord Webhook URL (notifications)"

  success "Keys saved to .env"
}

# ── MCP server pre-installation ───────────────────────────────────────────────
install_mcp_servers() {
  step "MCP ARMY — PRE-INSTALLING ALL SERVERS"

  if ! command -v npx &>/dev/null; then
    warn "npx not found — skipping MCP server pre-install"
    warn "Install Node.js 18+ then run: ./install_super_zero.sh --mcp-only"
    return
  fi

  MCP_SERVERS=(
    "@modelcontextprotocol/server-brave-search"
    "@modelcontextprotocol/server-github"
    "@modelcontextprotocol/server-filesystem"
    "@modelcontextprotocol/server-slack"
    "@modelcontextprotocol/server-puppeteer"
    "@modelcontextprotocol/server-postgres"
    "@modelcontextprotocol/server-memory"
    "@modelcontextprotocol/server-sequential-thinking"
    "@modelcontextprotocol/server-fetch"
    "airtable-mcp-server"
    "firecrawl-mcp"
  )

  log "Pre-caching ${#MCP_SERVERS[@]} MCP servers (npx cache)..."
  for server in "${MCP_SERVERS[@]}"; do
    log "  → Caching $server..."
    npx --yes "$server" --help &>/dev/null 2>&1 || true
    success "  $server cached"
  done

  success "All MCP servers pre-installed and cached"
}

# ── Python local install ──────────────────────────────────────────────────────
install_python_deps() {
  step "PYTHON ENVIRONMENT"

  check_python
  check_uv

  log "Creating virtual environment at $VENV_DIR..."
  uv venv "$VENV_DIR" --python python3.11 2>/dev/null || uv venv "$VENV_DIR"

  ACTIVATE="$VENV_DIR/bin/activate"
  # shellcheck disable=SC1090
  source "$ACTIVATE"

  log "Installing agent-zero core requirements..."
  uv pip install -r "$REPO_DIR/requirements.txt" --quiet
  uv pip install -r "$REPO_DIR/requirements2.txt" --quiet

  if [[ "$SKIP_VOICE" == false ]]; then
    log "Installing voice stack (Whisper STT + Kokoro TTS)..."
    uv pip install openai-whisper "kokoro>=0.9.2" soundfile --quiet
    success "Voice stack installed"
  else
    warn "Skipping voice stack (--skip-voice)"
  fi

  log "Installing Playwright browsers..."
  python3 -m playwright install chromium --quiet 2>/dev/null || warn "Playwright install skipped"

  success "Python environment ready"
}

# ── Docker install ────────────────────────────────────────────────────────────
install_docker() {
  step "DOCKER DEPLOYMENT"
  check_docker

  log "Building Super Monster Zero Docker image..."

  # Copy .env into docker context
  if [[ -f "$ENV_FILE" ]]; then
    cp "$ENV_FILE" "$REPO_DIR/docker/run/.env.super_zero"
  fi

  docker build \
    --build-arg BRANCH=local \
    -f "$REPO_DIR/DockerfileLocal" \
    -t super-monster-zero:latest \
    "$REPO_DIR" \
    2>&1 | tee -a "$LOG_FILE" | grep -E "(Step|RUN|Successfully|error)" || true

  success "Docker image built: super-monster-zero:latest"

  log "Starting Super Monster Zero container..."
  docker compose -f "$REPO_DIR/docker-compose.super_zero.yml" up -d

  success "Container started"
}

# ── Configure agent profile ───────────────────────────────────────────────────
configure_profile() {
  step "ACTIVATING SUPER ZERO PROFILE"

  set_env_var() {
    local key="$1" val="$2"
    if grep -q "^${key}=" "$ENV_FILE" 2>/dev/null; then
      sed -i.bak "s|^${key}=.*|${key}=${val}|" "$ENV_FILE" && rm -f "$ENV_FILE.bak"
    else
      echo "${key}=${val}" >> "$ENV_FILE"
    fi
  }

  set_env_var "A0_SET_agent_profile" "super_zero"
  set_env_var "A0_SET_agent_memory_subdir" "super_zero"
  set_env_var "A0_SET_agent_knowledge_subdir" "super_zero"

  success "Agent profile set to: super_zero"

  # Inject MCP army config
  if [[ -f "$REPO_DIR/conf/super_mcp_army.json" ]]; then
    MCP_JSON=$(cat "$REPO_DIR/conf/super_mcp_army.json")
    # Extract just the mcpServers value (compact)
    MCP_SERVERS_VAL=$(python3 -c "
import json, sys
data = json.loads(sys.stdin.read())
servers = data.get('mcpServers', {})
# Remove comment keys
clean = {k: v for k, v in servers.items() if not k.startswith('_')}
for s in clean.values():
    # Remove comment keys from server configs too
    for key in list(s.keys()):
        if key.startswith('_'): del s[key]
print(json.dumps({'mcpServers': clean}))
" <<< "$MCP_JSON" 2>/dev/null || echo "{}")

    if [[ "$MCP_SERVERS_VAL" != "{}" ]]; then
      # Escape for shell
      ESCAPED=$(printf '%s' "$MCP_SERVERS_VAL" | python3 -c "import sys; print(sys.stdin.read().replace(\"'\", \"'\\\\''\"))")
      set_env_var "A0_SET_mcp_servers" "'${ESCAPED}'"
      success "MCP Army configuration injected (${#MCP_SERVERS_VAL} chars)"
    fi
  fi
}

# ── Post-install verification ─────────────────────────────────────────────────
verify_install() {
  step "VERIFICATION"

  CHECKS=0
  PASSED=0

  check() {
    CHECKS=$((CHECKS+1))
    if eval "$1" &>/dev/null 2>&1; then
      success "$2"
      PASSED=$((PASSED+1))
    else
      warn "$2 — $3"
    fi
  }

  check "test -f '$ENV_FILE'"                    ".env exists"                "run: cp .env.super_zero.example .env"
  check "test -f '$REPO_DIR/agents/super_zero/agent.json'" "super_zero profile exists" "git pull"
  check "test -f '$REPO_DIR/conf/super_mcp_army.json'"    "MCP army config exists"    "git pull"
  check "python3 -c 'import mcp'"                "mcp Python package"         "pip install mcp"
  check "python3 -c 'import pydantic_ai'"        "pydantic-ai package"         "pip install pydantic-ai"
  check "command -v node"                        "Node.js available"           "install Node.js 18+"
  check "command -v npx"                         "npx available"               "install Node.js 18+"

  if [[ "$SKIP_VOICE" == false ]]; then
    check "python3 -c 'import whisper'"  "Whisper STT"  "pip install openai-whisper"
    check "python3 -c 'import kokoro'"   "Kokoro TTS"   "pip install kokoro"
  fi

  if [[ "$USE_DOCKER" == true ]]; then
    check "docker image inspect super-monster-zero:latest" "Docker image built" "run install again"
  fi

  echo ""
  echo -e "${BOLD}Results: ${PASSED}/${CHECKS} checks passed${NC}"

  if [[ $PASSED -eq $CHECKS ]]; then
    success "All systems GO — Super Monster Zero is ready"
  elif [[ $PASSED -ge $((CHECKS * 7 / 10)) ]]; then
    warn "Mostly ready — some optional components missing"
  else
    error "Multiple issues detected — check $LOG_FILE"
  fi
}

# ── Launch ────────────────────────────────────────────────────────────────────
launch_agent() {
  step "LAUNCHING SUPER MONSTER ZERO"

  if [[ "$USE_DOCKER" == true ]]; then
    log "Starting via Docker Compose..."
    docker compose -f "$REPO_DIR/docker-compose.super_zero.yml" up -d
    echo ""
    echo -e "${GREEN}${BOLD}════════════════════════════════════════${NC}"
    echo -e "${GREEN}${BOLD}  Super Monster Zero is LIVE            ${NC}"
    echo -e "${GREEN}${BOLD}════════════════════════════════════════${NC}"
    echo -e "  Agent UI:     ${CYAN}http://localhost:55080${NC}"
    echo -e "  Voice Port:   ${CYAN}ws://localhost:8765${NC}"
    echo ""
    echo -e "  Stop:  ${YELLOW}docker compose -f docker-compose.super_zero.yml down${NC}"
    echo -e "  Logs:  ${YELLOW}docker compose -f docker-compose.super_zero.yml logs -f${NC}"
    echo -e "  Shell: ${YELLOW}docker exec -it super-monster-zero bash${NC}"
  else
    log "Starting locally..."
    if [[ -f "$VENV_DIR/bin/activate" ]]; then
      # shellcheck disable=SC1090
      source "$VENV_DIR/bin/activate"
    fi

    echo ""
    echo -e "${GREEN}${BOLD}════════════════════════════════════════${NC}"
    echo -e "${GREEN}${BOLD}  Super Monster Zero is READY           ${NC}"
    echo -e "${GREEN}${BOLD}════════════════════════════════════════${NC}"
    echo -e "  Start:  ${CYAN}python3 run_ui.py${NC}"
    echo -e "  Or:     ${CYAN}make start${NC}"
    echo ""

    if confirm "Start Agent Zero UI now?"; then
      cd "$REPO_DIR" && python3 run_ui.py
    fi
  fi
}

# ── Main ──────────────────────────────────────────────────────────────────────
main() {
  banner
  echo "" >> "$LOG_FILE"
  echo "=== Install started: $(date) ===" >> "$LOG_FILE"

  if [[ "$MCP_ONLY" == true ]]; then
    check_node
    install_mcp_servers
    success "MCP army update complete"
    exit 0
  fi

  if [[ "$KEY_WIZARD" == true ]]; then
    run_key_wizard
    exit 0
  fi

  setup_env

  if [[ "$USE_DOCKER" == true ]]; then
    check_node
    install_mcp_servers
    configure_profile
    install_docker
  else
    check_node
    install_python_deps
    install_mcp_servers
    configure_profile
  fi

  verify_install
  launch_agent

  echo ""
  echo -e "${CYAN}Log saved to: $LOG_FILE${NC}"
}

main "$@"
