import asyncio
import os
import random

import discord

TOKEN = os.environ["DISCORD_TOKEN"]

MAX_CHARS = 2000

# ---- Jobs: add or edit entries here ----
JOBS = [
    {
        "name": "job1",
        "source_channel_id": 1256434091692396547,
        "message_id": 1577098963000238081,
        "target_id": 1428282926340112384,
        "min_seconds": 61 * 60,
        "max_seconds": 75 * 60,
    },
    {
        "name": "job2",
        "source_channel_id": 1428282591798100038,  # <- source channel ID
        "message_id": 1577392248893472821,         # <- message ID
        "target_id": 1428282591798100038,          # <- different target channel ID
        "min_seconds": 61 * 60,
        "max_seconds": 75 * 60,
    },
]


def chunk_text(text: str, limit: int = MAX_CHARS) -> list[str]:
    if not text:
        return []
    return [text[i : i + limit] for i in range(0, len(text), limit)]


client = discord.Client()


async def get_channel(channel_id: int):
    return client.get_channel(channel_id) or await client.fetch_channel(channel_id)


async def run_job(job: dict) -> None:
    name = job["name"]
    source = await get_channel(job["source_channel_id"])
    target = await get_channel(job["target_id"])

    msg = await source.fetch_message(job["message_id"])

    can_forward = getattr(msg, "is_forwardable", lambda: True)()
    if can_forward:
        await msg.forward(target)
        print(f"[{name}] Forwarded message.")
    else:
        text = msg.content + "".join(f"\n{a.url}" for a in msg.attachments)
        chunks = chunk_text(text)
        if not chunks:
            print(f"[{name}] Source message has no text or attachments to forward.")
            return
        for chunk in chunks:
            await target.send(chunk)
        print(f"[{name}] Sent message fallback in {len(chunks)} part(s).")


async def job_loop(job: dict) -> None:
    name = job["name"]
    while True:
        try:
            await run_job(job)
        except discord.NotFound:
            print(f"[{name}] Channel or message not found - check IDs.")
        except discord.Forbidden as e:
            method = getattr(getattr(e.response, "request_info", None), "method", "REQUEST")
            url = getattr(e.response, "url", "")
            print(f"[{name}] Forbidden {e.code} on {method} {url}: {e.text}")
        except discord.HTTPException as e:
            print(f"[{name}] HTTP error ({e.status} / {e.code}): {e.text}")
        except Exception as e:
            print(f"[{name}] Error: {type(e).__name__}: {e}")

        delay = random.uniform(job["min_seconds"], job["max_seconds"])
        print(f"[{name}] Next run in {delay / 60:.1f} minutes.")
        await asyncio.sleep(delay)


_started = False


@client.event
async def on_ready():
    global _started
    print(f"Logged in as {client.user}")
    if _started:
        return
    _started = True
    for job in JOBS:
        asyncio.create_task(job_loop(job))


client.run(TOKEN)
