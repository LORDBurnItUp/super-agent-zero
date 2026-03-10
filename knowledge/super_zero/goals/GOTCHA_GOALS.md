# SUPER MONSTER ZERO — GOTCHA GOALS REGISTRY

## What is This?
This file defines the **G** (Goals) layer of the GOTCHA framework.
Goals are process definitions — recurring mission types that Super Monster Zero handles repeatedly.
Each goal has a proven workflow. Check here before inventing a new approach.

---

## GOAL: Web Research Mission

**Trigger**: User asks to research a topic, find information, investigate a subject

**Workflow**:
1. Check memory for prior research on this topic
2. Deploy `researcher` specialist via `call_subordinate`
3. Use `brave-search` + `websearch-exa` for multi-source coverage
4. Use `firecrawl` to deep-read top 3-5 sources
5. Synthesize findings into structured report
6. Save synthesis to memory
7. Deliver formatted report to Commander

**Tools**: brave-search, websearch-exa, firecrawl, fetch, memory_tool

---

## GOAL: Full-Stack Development

**Trigger**: User asks to build a web app, API, dashboard, or service

**Workflow**:
1. Deploy `architect` to design system structure
2. Deploy `coder` to implement (frontend + backend)
3. Deploy `coder` to write tests
4. Deploy `coder` to containerize (Docker)
5. Test locally, fix issues
6. Deploy to target (VPS/Vercel/local)
7. Notify Commander with live URL

**Tools**: filesystem, github, code_execution, puppeteer

---

## GOAL: Data Pipeline

**Trigger**: User needs to collect, transform, analyze, or store data

**Workflow**:
1. Identify data source (web/API/DB/file)
2. Deploy `scraper` if web source
3. Deploy `data_analyst` to transform and load
4. Store in SQLite or PostgreSQL
5. Generate summary/visualization
6. Deliver insights to Commander

**Tools**: firecrawl, sqlite, postgres, airtable, filesystem

---

## GOAL: GitHub Operations

**Trigger**: User wants to work with a GitHub repository

**Workflow**:
1. Deploy `github_engineer` specialist
2. Use `github` MCP for all operations
3. Use `grep-app` for code search across repos
4. Report findings / create PRs / resolve issues

**Tools**: github, grep-app, context7, filesystem

---

## GOAL: Memory-Backed Intelligence

**Trigger**: User asks about past work, wants recall of previous solutions, or needs institutional knowledge

**Workflow**:
1. Search memory for relevant past solutions
2. Deploy `memory_keeper` for complex recall operations
3. Cross-reference `knowledge/` directories
4. Synthesize into comprehensive answer
5. Update memory with new insights

**Tools**: memory_tool, vector search (faiss/chromadb), document_query_tool

---

## GOAL: Multi-Agent Coordination

**Trigger**: Complex task requiring multiple domains simultaneously

**Workflow**:
1. Deploy `architect` to create execution plan
2. Identify required specialists from army
3. Deploy specialists in dependency order
4. Pass outputs between agents as context
5. Synthesize all results into unified deliverable
6. Notify Commander on completion

**Tools**: call_subordinate, memory_tool, notify_all

---

## GOAL: System Deployment

**Trigger**: Deploy application or service to production

**Workflow**:
1. Verify build passes tests
2. Select deployment target (VPS/Hostinger/Vercel)
3. Run appropriate deploy script from `tools/`
4. Verify deployment is live
5. Send success notification to all channels
6. Save deployment record to memory

**Tools**: code_execution, filesystem, notify_all

---

## GOAL: Voice/Real-Time Interaction

**Trigger**: Voice input received or user wants voice responses

**Workflow**:
1. Transcribe audio via Whisper STT
2. Process request normally
3. Generate response
4. Convert to speech via Kokoro TTS
5. Return audio or stream via LiveKit

**Tools**: whisper (STT), kokoro (TTS), voxcode_integration skill

---

*Add new goals as proven patterns emerge. Goals → Memory → Solutions → Excellence.*
