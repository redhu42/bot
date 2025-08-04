import os
from pyrogram import Client, filters
from yt_dlp import YoutubeDL
from dotenv import load_dotenv
from collections import deque

load_dotenv()

API_ID = int(os.getenv("API_ID"))
API_HASH = os.getenv("API_HASH")
BOT_TOKEN = os.getenv("BOT_TOKEN")

app = Client("music-bot", api_id=API_ID, api_hash=API_HASH, bot_token=BOT_TOKEN)
queue = deque()
current = None

YDL_OPTS = {
    'format': 'bestaudio/best',
    'noplaylist': True,
    'quiet': True,
    'outtmpl': 'downloads/%(title)s.%(ext)s',
    'postprocessors': [{'key': 'FFmpegExtractAudio', 'preferredcodec': 'mp3', 'preferredquality': '192'}]
}

async def play_next(message):
    global current
    if queue:
        query = queue.popleft()
        await message.reply("🔄 | Playing next: " + query)
        with YoutubeDL(YDL_OPTS) as ydl:
            info = ydl.extract_info(f"ytsearch:{query}" if not query.startswith("http") else query, download=False)
            entry = info['entries'][0] if 'entries' in info else info
            url = entry['webpage_url']
            title = entry['title']
            ydl.download([url])
            fname = f"downloads/{title}.mp3"
        await message.reply_audio(fname, title=title)
        os.remove(fname)
        await play_next(message)
    else:
        current = None

@app.on_message(filters.command("play"))
async def cmd_play(_, message):
    global current
    arg = message.text.split(None, 1)
    if len(arg) < 2:
        await message.reply("Usage: /play [song name or link]")
        return
    queue.append(arg[1])
    await message.reply(f"✅ Queued: {arg[1]}")
    if not current:
        current = True
        await play_next(message)

@app.on_message(filters.command("skip"))
async def cmd_skip(_, message):
    await message.reply("⏭️ Skipping…")
    await play_next(message)

@app.on_message(filters.command("stop"))
async def cmd_stop(_, message):
    queue.clear()
    await message.reply("⏹️ Stopped & cleared queue")

@app.on_message(filters.command("pause"))
async def cmd_pause(_, message):
    await message.reply("⏸️ Pause command received (not implemented yet)")

@app.on_message(filters.command("resume"))
async def cmd_resume(_, message):
    await message.reply("▶️ Resume command received (not implemented yet)")

@app.on_message(filters.command("queue"))
async def cmd_queue(_, message):
    if queue:
        text = "📋 Queue:\n" + "\n".join(f"{i+1}. {s}" for i, s in enumerate(queue))
    else:
        text = "Queue is empty."
    await message.reply(text)

@app.on_message(filters.command("all") & filters.group)
async def cmd_all(_, message):
    members = await app.get_chat_members(message.chat.id)
    mentions = " ".join(f"[{m.user.first_name}](tg://user?id={m.user.id})" for m in members if not m.user.is_bot)
    await message.reply(f"🔔 {mentions}")

@app.on_message(filters.command("admins") & filters.group)
async def cmd_admins(_, message):
    members = await app.get_chat_members(message.chat.id, filter="administrators")
    mentions = " ".join(f"[{m.user.first_name}](tg://user?id={m.user.id})" for m in members)
    await message.reply(f"🛡️ Admins:\n{mentions}")

@app.on_message(filters.command("playback+") | filters.command("playback-") | filters.command("volume"))
async def cmd_control(_, message):
    await message.reply("🔧 Audio control command received (not implemented)")

@app.on_message(filters.command("start"))
async def cmd_start(_, message):
    help_text = """
*🎵 Music Bot Commands*

/play — Play or queue song  
/pause — Pause (not implemented)  
/resume — Resume (not implemented)  
/skip — Skip current track  
/stop — Stop and clear the queue  
/queue — Show current queue  

/playback+ — Increase speed (not implemented)  
/playback- — Decrease speed (not implemented)  
/volume — Adjust volume (not implemented)

/all — Mention all members in group  
/admins — Mention all group admins
"""
    await message.reply(help_text, parse_mode="Markdown")

app.run()
