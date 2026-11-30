import os
import random

import discord
from discord.ext import tasks

SOURCE_CHANNEL_ID = 1256434091692396547  # channel where the message is
MESSAGE_ID = 1574463827351838722         # the message to forward
TARGET_ID = 1428282926340112384          # channel to send it to

TOKEN = os.environ["DISCORD_TOKEN"]

# Random wait between sends: 60 to 75 minutes
MIN_SECONDS = 60 * 60
MAX_SECONDS = 75 * 60


def next_interval_seconds() -> float:
    return random.uniform(MIN_SECONDS, MAX_SECONDS)


client = discord.Client()


@tasks.loop(seconds=3600)
async def forward_message():
    try:
        source = client.get_channel(SOURCE_CHANNEL_ID) or await client.fetch_channel(SOURCE_CHANNEL_ID)
        target = client.get_channel(TARGET_ID) or await client.fetch_channel(TARGET_ID)

        msg = await source.fetch_message(MESSAGE_ID)
        text = msg.content + "".join(f"\n{a.url}" for a in msg.attachments)
        await target.send(text)
        print("Forwarded message.")
    except discord.NotFound:
        print("Channel or message not found - check IDs.")
    except discord.Forbidden:
        print("Missing permissions - check channel permissions.")
    except Exception as e:
        print(f"Error: {e}")
    finally:
        forward_message.change_interval(seconds=next_interval_seconds())


@client.event
async def on_ready():
    print(f"Logged in as {client.user}")
    if not forward_message.is_running():
        forward_message.change_interval(seconds=next_interval_seconds())
        forward_message.start()


client.run(TOKEN)
