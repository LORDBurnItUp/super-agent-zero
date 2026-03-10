# SUPER MONSTER ZERO — MASTER ARCHITECTURE

## Overview

Super Monster Zero is the fusion of six elite AI agent systems into one supreme intelligence running on top of Agent Zero. This document serves as the definitive reference for the integrated architecture.

---

## 1. REPO FUSION MAP

| Repository | Role in Super Monster Zero | Key Integration Points |
|---|---|---|
| `agent-zero` | **Core Runtime** — OS execution, memory, sub-agents, MCP, web UI | Base framework, everything runs here |
| `openclaw` | **GOD MODE + GOTCHA Framework** — goals, orchestration, tools, context | `.a0proj/`, `voxcode/`, `tools/`, GOTCHA architecture |
| `oh-my-opencode` | **Smart Orchestration** — Sisyphus loop, LSP, AST-Grep, background agents | Sisyphus orchestrator, Ralph loop, multi-model routing |
| `ottomator-agents` | **Specialist Army** — 60+ specialized agents for every domain | RAG agents, knowledge graph, MCP army, web scrapers |
| `pydantic-ai` | **Structured Intelligence** — type-safe agents with Pydantic validation | Sub-agent type safety, structured extraction |
| `agents (livekit)` | **Voice Intelligence** — real-time audio, LiveKit sessions, voice agents | LiveKit plugins, Whisper STT, audio streaming |

---

## 2. CORE ARCHITECTURE LAYERS

```
┌─────────────────────────────────────────────────────────────┐
│                    SUPER MONSTER ZERO                        │
│                  (Supreme Commander Layer)                   │
│                                                              │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────────┐  │
│  │  GOTCHA      │  │  MCP ARMY    │  │  VOICE STACK     │  │
│  │  Framework   │  │  15+ servers │  │  Whisper+Kokoro  │  │
│  │  (openclaw)  │  │  (ottomator) │  │  LiveKit         │  │
│  └──────────────┘  └──────────────┘  └──────────────────┘  │
│                                                              │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────────┐  │
│  │  SISYPHUS    │  │  PYDANTIC-AI │  │  SPECIALIST      │  │
│  │  Orchestrator│  │  Sub-agents  │  │  AGENT ARMY      │  │
│  │  (opencode)  │  │  (pydantic)  │  │  (ottomator)     │  │
│  └──────────────┘  └──────────────┘  └──────────────────┘  │
│                                                              │
├─────────────────────────────────────────────────────────────┤
│                    AGENT ZERO CORE                           │
│   Memory │ Tools │ Browser │ SSH/Docker │ Task Scheduler    │
├─────────────────────────────────────────────────────────────┤
│                    MULTI-CLOUD LLM LAYER                     │
│   Anthropic │ OpenAI │ Google │ DeepSeek │ Ollama │ Azure   │
└─────────────────────────────────────────────────────────────┘
```

---

## 3. THE GOTCHA FRAMEWORK (OpenClaw)

The GOTCHA 6-layer architecture structures all operations:

```
G — Goals         → knowledge/super_zero/  (what needs to happen)
O — Orchestration → Super Monster Zero itself (you)
T — Tools         → skills/super_zero/ + python/helpers/ (deterministic execution)
C — Context       → knowledge/ + memory/ (reference material)
H — Hard Prompts  → agents/super_zero/prompts/ (reusable templates)
A — Args          → .env + settings (behavior configuration)
```

**Key Principle**: LLMs handle probabilistic reasoning. Tools/scripts handle deterministic execution. GOTCHA bridges them.

---

## 4. MEMORY ARCHITECTURE

```
memory/
├── default/               — Active session memories
│   ├── memories/          — Episodic memory (conversations, events)
│   └── solutions/         — Indexed solutions to past problems
├── super_zero/            — Super Monster Zero specific memory silo
│   ├── army_patterns/     — Successful agent army deployment patterns
│   ├── mcp_solutions/     — MCP server integration solutions
│   └── voxcode_sessions/  — Voice coding session logs
└── chromadb/              — Vector embeddings (semantic search)

Heartbeat: python/helpers/memory_consolidation.py (background process)
```

---

## 5. MCP ARMY ARCHITECTURE

Full configuration: `usr/super_mcp_army.json`

**Tier 1 — Search & Research**:
- `brave-search`: Real-time web search
- `websearch-exa`: Semantic web search
- `grep-app`: Code search across GitHub
- `context7`: Library documentation

**Tier 2 — Data & Storage**:
- `filesystem`: Local file operations
- `sqlite`: Local databases
- `postgres`: Production databases
- `airtable`: Structured data
- `memory`: Knowledge graph

**Tier 3 — Actions & Integrations**:
- `github`: Repository operations
- `slack`: Team communication
- `firecrawl`: Web scraping
- `puppeteer`: Browser automation
- `fetch`: HTTP requests

**Tier 4 — Reasoning**:
- `sequential-thinking`: Complex problem decomposition

**Tier 5 — Agent Coordination**:
- `agent-zero-http`: Remote agent-zero instances
- `agent-zero-sse`: Streaming agent connections

---

## 6. SPECIALIST AGENT ARMY (Ottomator)

Deployable via `skills/super_zero/agent_army_deploy.py`:

| Specialist | Domain | Best Model |
|---|---|---|
| `architect` | System design, planning | claude-opus-4-6 |
| `researcher` | Web research, information gathering | claude-sonnet-4-6 |
| `coder` | Full-stack development | deepseek-coder |
| `data_analyst` | Data analysis, database queries | claude-sonnet-4-6 |
| `scraper` | Web scraping, content extraction | claude-sonnet-4-6 |
| `communicator` | Reports, Slack, notifications | claude-haiku-4-5 |
| `memory_keeper` | Knowledge management | gemini-2.0-flash |
| `github_engineer` | GitHub operations | claude-sonnet-4-6 |

Additional specialists from ottomator-agents (available as reference):
- `agentic-rag-knowledge-graph` — Knowledge graph RAG
- `crawl4AI-agent` — Advanced crawling with AI
- `docling-rag-agent` — Document RAG with Docling
- `pydantic-ai-langfuse` — Observability and tracing
- `livekit-agent` — Real-time voice agent
- `graphiti-agent` — Temporal knowledge graphs
- `streambuzz-agent` — YouTube/streaming intelligence

---

## 7. VOICE STACK

```
Voice Pipeline:
  Audio In → Whisper STT → Super Monster Zero → Kokoro TTS → Audio Out
                 ↑                                    ↑
            LiveKit stream                    LiveKit stream

Voice Coding (Voxcode):
  Speech → Transcription → Code Intelligence → Completion → TTS Response
               ↑
         Tree-sitter AST
         LSP server
```

Configuration:
- STT: `stt_model_size = "base"` (or "small", "medium", "large")
- TTS: `tts_kokoro = true`
- LiveKit URL: `LIVEKIT_URL` env var

---

## 8. MULTI-CLOUD LLM ROUTING

Via Agent Zero's LiteLLM integration:

```python
# Routing strategy
REASONING_HEAVY   → anthropic/claude-opus-4-6
GENERAL_CHAT      → anthropic/claude-sonnet-4-6
FAST_RESPONSES    → anthropic/claude-haiku-4-5 or google/gemini-2.0-flash
CODE_GENERATION   → deepseek/deepseek-coder
MULTIMODAL        → google/gemini-2.5-pro or anthropic/claude-sonnet-4-6
LOCAL_PRIVATE     → ollama/llama3.3
EMBEDDINGS        → huggingface/sentence-transformers/all-MiniLM-L6-v2
```

---

## 9. OPENCLAW INFRASTRUCTURE

When OpenClaw NextJS cluster is running:

```
Port 3000  → NextJS Dashboard (12-tab cyberpunk UI)
Port 55080 → Agent Zero Web UI
Port 8765  → Voxcode WebSocket server

Dashboard Features:
  - Spline 3D real-time variable injection
  - WebRTC 10-camera setup (Agent Douglas slot 1)
  - Black Hole login transition → 12-tab workspace
  - Matrix/data stream animations
  - Live memory heartbeat visualization
```

Key files:
- `openclaw/next-infastructure-scrapers/app/api/spline/route.ts` — 3D data push
- `openclaw/tools/memory/heartbeat.py` — Continuous ChromaDB indexing
- `openclaw/voxcode/src/voxcode/ai/providers.py` — LiteLLM config

---

## 10. NOTIFICATION ARCHITECTURE

```
Event → notify_all() skill
  ├── Slack:    SLACK_WEBHOOK_URL or SLACK_BOT_TOKEN + SLACK_CHANNEL_ID
  ├── Telegram: TELEGRAM_BOT_TOKEN + TELEGRAM_CHAT_ID
  └── Discord:  DISCORD_WEBHOOK_URL
```

Skills: `skills/super_zero/notify_all.py`
MCP: `mcpServers.slack` (for advanced Slack operations)

---

## 11. DEPLOYMENT MATRIX

| Target | Method | Tool |
|---|---|---|
| Local Docker | `docker run` | `code_exe` tool |
| VPS | SSH + scripts | `tools/deploy_vps.py` |
| Hostinger | FTP + MySQL | `tools/deploy_hostinger.py` |
| Vercel | Vercel MCP | MCP server |
| Cloud (AWS/GCP/Azure) | CLI | `code_exe` + cloud SDKs |

---

## 12. PYDANTIC-AI INTEGRATION

For structured agent outputs:

```python
from pydantic_ai import Agent
from pydantic import BaseModel

class ResearchResult(BaseModel):
    summary: str
    sources: list[str]
    confidence: float

research_agent = Agent(
    model="anthropic/claude-sonnet-4-6",
    result_type=ResearchResult,
    system_prompt="You are a precise research specialist."
)
```

Use pydantic-ai sub-agents when you need:
- Guaranteed structured output from LLMs
- Type-validated API interactions
- Data extraction with schema enforcement
- Classification with confidence scores

---

*Super Monster Zero Architecture v1.0 — Forged from 6 elite repos*
