# dm_bot.py
import os
import json
import logging
from pathlib import Path

import discord
from discord.ext import commands
from dotenv import load_dotenv

load_dotenv()
TOKEN = os.getenv("DISCORD_TOKEN")

DATA_DIR = Path("data")
DATA_DIR.mkdir(exist_ok=True)
USER_PREFS_FILE = DATA_DIR / "user_alerts.json"       
ALERTS_BY_USER_FILE = DATA_DIR / "alerts_by_user.json"  

SEND_MODE = os.getenv("SEND_MODE") == "1"

Path("logging").mkdir(exist_ok=True)
handler = logging.FileHandler(filename='logging/discord_dm.log', encoding='utf-8', mode='a')

intents = discord.Intents.default()
intents.members = True
intents.message_content = not SEND_MODE

bot = commands.Bot(command_prefix='!', intents=intents)

def _load_json(path: Path, default):
    try:
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)
    except FileNotFoundError:
        return default

def _save_json(path: Path, obj):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(obj, f, indent=2)

def _normalize_keywords(raw: str):
    raw = raw.strip().strip('"').strip("'")
    parts = [p.strip() for p in raw.split(",")] if "," in raw else raw.split()
    seen, out = set(), []
    for p in parts:
        k = p.lower()
        if k and k not in seen:
            seen.add(k)
            out.append(k)
    return out

async def _send_alerts_and_close():
    alerts_map = _load_json(ALERTS_BY_USER_FILE, {})
    if not alerts_map:
        print("ℹ No per-user alerts to send.")
        await bot.close()
        return

    for uid, messages in alerts_map.items():
        try:
            user = await bot.fetch_user(int(uid))
        except Exception as e:
            print(f"Could not fetch user {uid}: {e}")
            continue
        if not messages:
            continue

        body = "**Food Alert!**\n\n" + "\n".join(f"- {m}" for m in messages)
        try:
            await user.send(body)
            print(f"Sent DM to user {uid} ({getattr(user, 'name', 'unknown')})")
        except discord.Forbidden:
            print(f"Cannot DM user {uid} — DMs disabled or blocked")
        except Exception as e:
            print(f"Error sending to user {uid}: {e}")



    await bot.close()

@bot.event
async def on_ready():
    print(f"Bot ready as {bot.user} (send_mode={SEND_MODE})")
    if SEND_MODE:
        await _send_alerts_and_close()

if not SEND_MODE:
    @bot.command(name="alert", help='Add keywords to your watchlist. Example: !alert "lasagna, chicken parm, soup"')
    async def alert_add(ctx, *, keywords: str = None):
        """Add keywords to your personal alert list."""
        if not keywords:
            return await ctx.reply('Usage: `!alert "lasagna, chicken parm"` or `!alert wings pizza`', mention_author=False)

        prefs = _load_json(USER_PREFS_FILE, {})
        uid = str(ctx.author.id)
        new_keys = _normalize_keywords(keywords)

        user_entry = prefs.get(uid, {"keywords": []})
        merged = sorted(set(user_entry.get("keywords", [])) | set(new_keys))
        user_entry["keywords"] = merged
        prefs[uid] = user_entry
        _save_json(USER_PREFS_FILE, prefs)

        await ctx.reply(f"✅ Added! I’ll alert you for: {', '.join(merged)}", mention_author=False)

    @bot.command(name="alerts", help="List, remove, or clear your alerts. Usage: !alerts list | !alerts remove <k1,k2> | !alerts clear")
    async def alerts_manage(ctx, action: str = "list", *, rest: str = ""):
        prefs = _load_json(USER_PREFS_FILE, {})
        uid = str(ctx.author.id)
        user_entry = prefs.get(uid, {"keywords": []})
        current = user_entry.get("keywords", [])

        action = action.lower()
        if action == "list":
            if current:
                return await ctx.reply("Your alert keywords: " + ", ".join(current), mention_author=False)
            return await ctx.reply("You have no alert keywords yet. Add some with `!alert ...`", mention_author=False)

        if action == "remove":
            to_remove = set(_normalize_keywords(rest))
            if not to_remove:
                return await ctx.reply("Usage: `!alerts remove wings,pizza`", mention_author=False)
            new_list = [k for k in current if k not in to_remove]
            prefs[uid] = {"keywords": new_list}
            _save_json(USER_PREFS_FILE, prefs)
            return await ctx.reply("Removed. Now tracking: " + (", ".join(new_list) if new_list else "(none)"), mention_author=False)

        if action == "clear":
            prefs[uid] = {"keywords": []}
            _save_json(USER_PREFS_FILE, prefs)
            return await ctx.reply("Cleared your alert keywords.", mention_author=False)

        return await ctx.reply("Unknown action. Try: `!alerts list`, `!alerts remove ...`, or `!alerts clear`.", mention_author=False)

bot.run(TOKEN, log_handler=handler, log_level=logging.INFO)
