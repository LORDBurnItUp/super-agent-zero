"""
Super Monster Zero Skill: Agent Army Deployer
Source: ottomator-agents/mcp-agent-army + openclaw orchestration

Deploys a coordinated army of specialized sub-agents for complex tasks.
Each agent is a specialist. Super Monster Zero is the Supreme Commander.

Usage:
    result = deploy_agent_army("Research and build a full-stack app for tracking crypto prices")
    result = deploy_agent_army("Scrape 50 competitor websites, analyze their pricing, write a report")
"""

import json
import os
from typing import Optional


SPECIALIST_REGISTRY = {
    "researcher": {
        "role": "Deep web researcher. Uses Brave Search, Firecrawl, Exa. Returns structured findings.",
        "tools": ["brave-search", "firecrawl", "websearch-exa", "fetch"],
        "model": "anthropic/claude-sonnet-4-6",
    },
    "coder": {
        "role": "Senior full-stack developer. Writes, tests, and deploys production code.",
        "tools": ["filesystem", "github", "code_execution"],
        "model": "deepseek/deepseek-coder",
    },
    "data_analyst": {
        "role": "Data analyst and database specialist. Queries, transforms, and visualizes data.",
        "tools": ["sqlite", "postgres", "airtable", "filesystem"],
        "model": "anthropic/claude-sonnet-4-6",
    },
    "communicator": {
        "role": "Communications specialist. Manages Slack, drafts reports, sends notifications.",
        "tools": ["slack", "filesystem", "fetch"],
        "model": "anthropic/claude-haiku-4-5",
    },
    "scraper": {
        "role": "Web scraping specialist. Extracts structured data from any website.",
        "tools": ["firecrawl", "puppeteer", "fetch", "brave-search"],
        "model": "anthropic/claude-sonnet-4-6",
    },
    "memory_keeper": {
        "role": "Memory and knowledge specialist. Stores, retrieves, and synthesizes information.",
        "tools": ["memory", "filesystem", "sqlite"],
        "model": "google/gemini-2.0-flash",
    },
    "github_engineer": {
        "role": "GitHub operations specialist. PRs, issues, code review, repo management.",
        "tools": ["github", "filesystem", "grep-app"],
        "model": "anthropic/claude-sonnet-4-6",
    },
    "architect": {
        "role": "System architect. Designs system structures, plans multi-agent workflows, reasons deeply.",
        "tools": ["sequential-thinking", "context7", "filesystem"],
        "model": "anthropic/claude-opus-4-6",
    },
}


def get_army_manifest() -> str:
    """
    Returns the full manifest of available specialist agents.

    Returns:
        JSON string listing all specialists with their roles and tools
    """
    manifest = {
        name: {
            "role": spec["role"],
            "tools": spec["tools"],
            "model": spec["model"],
        }
        for name, spec in SPECIALIST_REGISTRY.items()
    }
    return json.dumps({
        "army_size": len(manifest),
        "specialists": manifest,
        "supreme_commander": "super_zero",
        "deployment_mode": "call_subordinate",
        "instructions": (
            "To deploy a specialist, use Agent Zero's call_subordinate tool. "
            "Pass the specialist's role as the system prompt. "
            "Chain specialists for complex workflows. "
            "Always synthesize results back to the Commander."
        )
    }, indent=2)


def build_specialist_prompt(specialist_name: str, task: str, context: Optional[str] = None) -> str:
    """
    Build a complete subordinate agent prompt for a given specialist and task.

    Args:
        specialist_name: One of the specialist names from SPECIALIST_REGISTRY
        task: The specific task for this specialist
        context: Optional context from previous agents or the Commander

    Returns:
        Complete system prompt for the subordinate agent
    """
    if specialist_name not in SPECIALIST_REGISTRY:
        available = ", ".join(SPECIALIST_REGISTRY.keys())
        return json.dumps({
            "error": f"Unknown specialist: {specialist_name}",
            "available": available
        })

    spec = SPECIALIST_REGISTRY[specialist_name]
    tools_str = ", ".join(spec["tools"])

    prompt = f"""## SUBORDINATE AGENT: {specialist_name.upper()}

**Appointed by**: Super Monster Zero (Supreme Commander)
**Mission**: {task}

**Your Role**: {spec["role"]}

**Available MCP Tools**: {tools_str}

**Operating Rules**:
1. Execute the mission fully — do not stop partway
2. Use your specialized tools for every relevant action
3. Return structured, actionable results
4. If blocked, document exactly what you need from Commander
5. Optimize for speed and accuracy

**Context from Commander**:
{context or "No additional context provided."}

Execute your mission and report complete results.
"""
    return prompt


def plan_army_deployment(objective: str) -> str:
    """
    Given a high-level objective, plan which specialists to deploy and in what order.

    Args:
        objective: The high-level goal to accomplish

    Returns:
        JSON deployment plan
    """
    # This is a heuristic planner — in production this would call an LLM
    keywords_to_specialists = {
        "research": "researcher",
        "search": "researcher",
        "find": "researcher",
        "code": "coder",
        "build": "coder",
        "develop": "coder",
        "deploy": "coder",
        "database": "data_analyst",
        "data": "data_analyst",
        "analyze": "data_analyst",
        "slack": "communicator",
        "notify": "communicator",
        "report": "communicator",
        "scrape": "scraper",
        "crawl": "scraper",
        "extract": "scraper",
        "remember": "memory_keeper",
        "store": "memory_keeper",
        "github": "github_engineer",
        "pr": "github_engineer",
        "architecture": "architect",
        "design": "architect",
        "plan": "architect",
    }

    objective_lower = objective.lower()
    selected = []
    for keyword, specialist in keywords_to_specialists.items():
        if keyword in objective_lower and specialist not in selected:
            selected.append(specialist)

    if not selected:
        selected = ["researcher", "coder"]  # Default army

    # Architect always goes first for complex multi-agent plans
    if len(selected) > 2 and "architect" not in selected:
        selected.insert(0, "architect")

    return json.dumps({
        "objective": objective,
        "deployment_order": selected,
        "total_agents": len(selected),
        "estimated_phases": len(selected),
        "specialists": {
            name: SPECIALIST_REGISTRY[name]["role"]
            for name in selected
            if name in SPECIALIST_REGISTRY
        },
        "commander_note": (
            "Deploy these agents sequentially using call_subordinate. "
            "Pass results from each agent as context to the next. "
            "Final synthesis is YOUR job as Supreme Commander."
        )
    }, indent=2)
