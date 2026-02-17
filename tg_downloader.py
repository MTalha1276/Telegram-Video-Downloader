import os
import asyncio
from telethon import TelegramClient
from tqdm import tqdm

api_id = 1111
api_hash = "11111"

DOWNLOAD_DIR = "videos"
os.makedirs(DOWNLOAD_DIR, exist_ok=True)

MAX_CONCURRENT_DOWNLOADS = 5

async def main():
    client = TelegramClient("session", api_id, api_hash)
    await client.start()

    print("Scanning videos...")

    messages = []
    async for msg in client.iter_messages("me"):
        if msg.video:
            messages.append(msg)

    total = len(messages)
    print(f"Found {total} videos")

    progress = tqdm(total=total)
    semaphore = asyncio.Semaphore(MAX_CONCURRENT_DOWNLOADS)

    async def download(msg):
        async with semaphore:
            path = f"{DOWNLOAD_DIR}/{msg.id}.mp4"

            if os.path.exists(path):
                progress.update(1)
                return

            try:
                await msg.download_media(file=path)
            except Exception as e:
                print("Error:", e)

            progress.update(1)

    await asyncio.gather(*(download(m) for m in messages))

    print("All downloads finished.")
    await client.disconnect()

asyncio.run(main())
