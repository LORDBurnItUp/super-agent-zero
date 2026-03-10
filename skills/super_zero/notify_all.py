"""
Super Monster Zero Skill: Unified Notification Hub
Source: openclaw/tools/notify + slack/telegram/discord integrations

Sends alerts to all configured channels simultaneously:
- Slack (via webhook or bot token)
- Telegram
- Discord

Usage (as Agent Zero skill):
    notify_all("Task complete: deployed to production")
    notify_all("Critical error in memory pipeline", level="error")
    notify_all("Slack only", slack_only=True)
"""

import os
import json
import urllib.request
import urllib.parse
from typing import Literal


def notify_all(
    message: str,
    level: Literal["info", "success", "warning", "error"] = "info",
    slack_only: bool = False,
    telegram_only: bool = False,
    discord_only: bool = False,
) -> str:
    """
    Send notification to all configured channels.

    Args:
        message: The notification message
        level: Severity level — affects emoji prefix
        slack_only: Send only to Slack
        telegram_only: Send only to Telegram
        discord_only: Send only to Discord

    Returns:
        JSON string with delivery status per channel
    """
    emoji_map = {"info": "ℹ️", "success": "✅", "warning": "⚠️", "error": "🚨"}
    prefix = emoji_map.get(level, "ℹ️")
    full_message = f"{prefix} [Super Monster Zero] {message}"

    results = {}

    if not telegram_only and not discord_only:
        results["slack"] = _send_slack(full_message)

    if not slack_only and not discord_only:
        results["telegram"] = _send_telegram(full_message)

    if not slack_only and not telegram_only:
        results["discord"] = _send_discord(full_message)

    return json.dumps(results, indent=2)


def _send_slack(message: str) -> dict:
    webhook_url = os.getenv("SLACK_WEBHOOK_URL")
    bot_token = os.getenv("SLACK_BOT_TOKEN")
    channel_id = os.getenv("SLACK_CHANNEL_ID")

    try:
        if webhook_url:
            payload = json.dumps({"text": message}).encode("utf-8")
            req = urllib.request.Request(
                webhook_url,
                data=payload,
                headers={"Content-Type": "application/json"}
            )
            urllib.request.urlopen(req, timeout=10)
            return {"status": "ok", "method": "webhook"}

        elif bot_token and channel_id:
            payload = json.dumps({"channel": channel_id, "text": message}).encode("utf-8")
            req = urllib.request.Request(
                "https://slack.com/api/chat.postMessage",
                data=payload,
                headers={
                    "Content-Type": "application/json",
                    "Authorization": f"Bearer {bot_token}"
                }
            )
            with urllib.request.urlopen(req, timeout=10) as resp:
                result = json.loads(resp.read())
                return {"status": "ok" if result.get("ok") else "error", "method": "api"}

        return {"status": "skipped", "reason": "no credentials configured"}

    except Exception as e:
        return {"status": "error", "error": str(e)}


def _send_telegram(message: str) -> dict:
    bot_token = os.getenv("TELEGRAM_BOT_TOKEN")
    chat_id = os.getenv("TELEGRAM_CHAT_ID")

    if not bot_token or not chat_id:
        return {"status": "skipped", "reason": "no credentials configured"}

    try:
        payload = json.dumps({
            "chat_id": chat_id,
            "text": message,
            "parse_mode": "HTML"
        }).encode("utf-8")

        req = urllib.request.Request(
            f"https://api.telegram.org/bot{bot_token}/sendMessage",
            data=payload,
            headers={"Content-Type": "application/json"}
        )
        with urllib.request.urlopen(req, timeout=10) as resp:
            result = json.loads(resp.read())
            return {"status": "ok" if result.get("ok") else "error"}

    except Exception as e:
        return {"status": "error", "error": str(e)}


def _send_discord(message: str) -> dict:
    webhook_url = os.getenv("DISCORD_WEBHOOK_URL")

    if not webhook_url:
        return {"status": "skipped", "reason": "no credentials configured"}

    try:
        payload = json.dumps({"content": message}).encode("utf-8")
        req = urllib.request.Request(
            webhook_url,
            data=payload,
            headers={"Content-Type": "application/json"}
        )
        urllib.request.urlopen(req, timeout=10)
        return {"status": "ok"}

    except Exception as e:
        return {"status": "error", "error": str(e)}
