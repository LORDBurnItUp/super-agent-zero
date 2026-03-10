# SUPER MONSTER ZERO — MCP ARMY FIELD GUIDE

## Quick Reference

Load the full MCP army: Settings → MCP Servers → paste contents of `usr/super_mcp_army.json`

---

## MCP SERVER REFERENCE

### brave-search
**Purpose**: Real-time web search with privacy focus
**Best for**: Current events, news, quick fact lookup
**ENV**: `BRAVE_API_KEY`
**Install**: `npx -y @modelcontextprotocol/server-brave-search`

### github
**Purpose**: Full GitHub API access
**Best for**: PRs, issues, commits, code search, repo management
**ENV**: `GITHUB_TOKEN` (Personal Access Token with repo scope)
**Install**: `npx -y @modelcontextprotocol/server-github`

### filesystem
**Purpose**: Local file system read/write
**Best for**: Working with local files safely and systematically
**ENV**: `LOCAL_FILE_DIR` (directory to expose)
**Install**: `npx -y @modelcontextprotocol/server-filesystem`

### slack
**Purpose**: Slack messaging and channel management
**Best for**: Sending alerts, reading threads, managing channels
**ENV**: `SLACK_BOT_TOKEN`, `SLACK_TEAM_ID`
**Install**: `npx -y @modelcontextprotocol/server-slack`

### airtable
**Purpose**: Airtable database operations
**Best for**: CRM, project tracking, structured data
**ENV**: `AIRTABLE_API_KEY`
**Install**: `npx -y airtable-mcp-server`

### firecrawl
**Purpose**: Advanced web scraping and crawling
**Best for**: Extracting content from complex websites, sitemaps
**ENV**: `FIRECRAWL_API_KEY`
**Install**: `npx -y firecrawl-mcp`

### sqlite
**Purpose**: Local SQLite database
**Best for**: Persistent local data storage, quick DB operations
**ENV**: `SQLITE_DB_DIR`
**Install**: Docker — `mcp/sqlite` image

### context7 (oh-my-opencode)
**Purpose**: Up-to-date library documentation
**Best for**: Looking up API docs, library functions, framework guides
**URL**: `https://mcp.context7.com/mcp`
**Type**: SSE (no install needed)

### websearch-exa (oh-my-opencode)
**Purpose**: Semantic web search via Exa AI
**Best for**: Finding relevant content, research, deep topic exploration
**ENV**: `EXA_API_KEY`
**URL**: `https://mcp.exa.ai/mcp?tools=web_search_exa`
**Type**: SSE

### grep-app (oh-my-opencode)
**Purpose**: Code search across public GitHub repos
**Best for**: Finding code examples, implementations, patterns
**URL**: `https://grep.app/mcp`
**Type**: SSE (no auth needed)

### agent-zero-http (openclaw)
**Purpose**: Connect to remote Agent Zero instances
**Best for**: Distributed agent coordination, remote execution
**URL**: Configured per deployment
**Type**: streamable-http

### puppeteer
**Purpose**: Headless browser automation
**Best for**: Screenshots, form filling, SPAs, complex web interactions
**Install**: `npx -y @modelcontextprotocol/server-puppeteer`

### postgres
**Purpose**: PostgreSQL database
**Best for**: Production databases, complex SQL queries
**ENV**: `POSTGRES_CONNECTION_STRING`
**Install**: `npx -y @modelcontextprotocol/server-postgres`

### memory
**Purpose**: Persistent knowledge graph
**Best for**: Cross-session memory, relationship mapping
**Install**: `npx -y @modelcontextprotocol/server-memory`

### sequential-thinking
**Purpose**: Step-by-step reasoning chains
**Best for**: Complex problem decomposition, systematic planning
**Install**: `npx -y @modelcontextprotocol/server-sequential-thinking`

### fetch
**Purpose**: HTTP fetch for any URL
**Best for**: APIs, RSS feeds, simple web content
**Install**: `npx -y @modelcontextprotocol/server-fetch`

---

## LOADING INSTRUCTIONS

### Method 1: Full Army (Recommended)
1. Open Agent Zero Settings → MCP Servers
2. Replace the content with the contents of `usr/super_mcp_army.json`
3. Remove servers you don't have API keys for (or they'll fail silently)
4. Save and restart

### Method 2: Selective Loading
Paste only the servers you need into Settings → MCP Servers:
```json
{
  "mcpServers": {
    "brave-search": { ... },
    "github": { ... }
  }
}
```

### Method 3: Environment Variable
```bash
# In .env:
A0_SET_mcp_servers='{"mcpServers": {"brave-search": {...}}}'
```

---

## TROUBLESHOOTING

| Problem | Solution |
|---|---|
| Server fails to start | Check API key is set in .env |
| npx command not found | Install Node.js 18+ |
| Docker server fails | Ensure Docker is running |
| SSE server unreachable | Check internet connection and URL |
| Timeout errors | Increase `mcp_client_init_timeout` in settings |

---

## ADDING NEW MCP SERVERS

1. Find server at [PulseMCP](https://pulsemcp.com) or [MCP Hub](https://github.com/modelcontextprotocol/servers)
2. Add to `usr/super_mcp_army.json`
3. Add required env vars to `.env`
4. Reload Agent Zero settings

---

*MCP Army Field Guide v1.0 — 15+ servers at your command*
