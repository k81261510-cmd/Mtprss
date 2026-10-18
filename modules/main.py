import os
import re
import sys
import json
import time
import asyncio

try:
    asyncio.get_event_loop()
except RuntimeError:
    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)

import logging
import requests
import subprocess
from urllib.parse import quote, urlparse

try:
    import static_ffmpeg
    static_ffmpeg.add_paths()
except Exception:
    pass

import core as helper
from utils import progress_bar
from vars import API_ID, API_HASH, BOT_TOKEN, WEBHOOK, PORT
from aiohttp import ClientSession, web
from pyromod import listen
from subprocess import getstatusoutput

from pyrogram import Client, filters
from pyrogram.types import Message, InlineKeyboardButton, InlineKeyboardMarkup
from pyrogram.errors import FloodWait
from style import Ashu
from classplus import is_classplus_url, sign_classplus_url, extract_content_id

logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO
)
logger = logging.getLogger("main")

# Initialize the bot
bot = Client(
    "bot",
    api_id=API_ID,
    api_hash=API_HASH,
    bot_token=BOT_TOKEN
)

# Define aiohttp routes for 24/7 web service & Render health check
routes = web.RouteTableDef()

@routes.get("/", allow_head=True)
async def root_route_handler(request):
    return web.json_response({
        "status": "online",
        "bot": "Ultimate Video Downloader Bot",
        "message": "Bot is running 24/7"
    })

async def web_server():
    web_app = web.Application(client_max_size=30000000)
    web_app.add_routes(routes)
    return web_app


@bot.on_message(filters.command(["start"]))
async def start_handler(bot: Client, m: Message):
    keyboard = InlineKeyboardMarkup([
        [
            InlineKeyboardButton("⚡ Classplus (/cp)", callback_data="cp_help"),
            InlineKeyboardButton("📑 Batch (.txt)", callback_data="batch_help")
        ],
        [
            InlineKeyboardButton("📖 Help & Guide", callback_data="full_help")
        ]
    ])
    await m.reply_text(Ashu.START_TEXT, reply_markup=keyboard)


@bot.on_message(filters.command(["help"]))
async def help_handler(bot: Client, m: Message):
    await m.reply_text(Ashu.HELP_TEXT)


@bot.on_message(filters.command("stop"))
async def restart_handler(_, m: Message):
    await m.reply_text("♦ **Bot is restarting...**", quote=True)
    os.execl(sys.executable, sys.executable, *sys.argv)


async def process_single_video(
    bot: Client,
    m: Message,
    raw_url: str,
    raw_name: str,
    raw_q: str,
    token: str = "no",
    thumb: str = "no",
    caption_extra: str = ""
):
    """
    Core downloader & uploader for any single stream or video link:
    Handles Classplus DRM/NDRM, PW, YouTube, VisionIAS, Careerwill, Drive, M3U8, MPD, MP4.
    """
    status_msg = await m.reply_text("🔄 **Analyzing URL and stream configuration...**")
    
    clean_url, manual_keys = helper.extract_keys_from_url_string(raw_url)
    resolved_url = clean_url
    cp_keys = list(manual_keys)
    media_type = "Direct Stream / Video"

    # 1. Google Drive handling
    if "drive.google.com" in resolved_url:
        resolved_url = resolved_url.replace("file/d/", "uc?export=download&id=").replace("/view?usp=sharing", "").replace("/view", "")
        media_type = "Google Drive"

    # 2. VisionIAS handling
    elif "visionias" in resolved_url:
        media_type = "VisionIAS Stream"
        try:
            async with ClientSession() as session:
                headers = {
                    'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
                    'Referer': 'http://www.visionias.in/',
                    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
                }
                async with session.get(resolved_url, headers=headers) as resp:
                    text = await resp.text()
                    m3u8_match = re.search(r'(https://[^\s"\']+playlist\.m3u8[^\s"\']*)', text)
                    if m3u8_match:
                        resolved_url = m3u8_match.group(1)
        except Exception as e:
            logger.warning(f"VisionIAS playlist extraction error: {e}")

    # 3. Classplus / contentHashId handling
    elif is_classplus_url(resolved_url) or 'contenthashid' in resolved_url.lower() or 'contenthashidl' in resolved_url.lower() or extract_content_id(resolved_url):
        await status_msg.edit("🔑 **Signing Classplus URL and resolving DRM keys...**")
        sign_res = sign_classplus_url(resolved_url, token=token)
        if not sign_res["success"]:
            await status_msg.edit(f"❌ **Classplus API Signing Failed:**\n`{sign_res.get('error', 'Unknown error')}`")
            return
        resolved_url = sign_res["url"]
        cp_keys.extend(sign_res.get("keys", []))
        media_type = sign_res.get("media_type", "ClassPlus Video")

    # 4. PhysicsWallah (PW) handling
    elif any(x in resolved_url for x in ["d1d34p8vz63oiq", "sec1.pw.live", "pw.live", "penpencil"]):
        media_type = "PhysicsWallah (PW)"
        if token and token.lower() != "no":
            encoded_url = quote(resolved_url, safe='')
            resolved_url = f"https://anonymouspwplayer-907e62cf4891.herokuapp.com/pw?url={encoded_url}&token={token}"

    # 5. Careerwill handling
    elif '/master.mpd' in resolved_url and "cloudfront.net" in resolved_url:
        media_type = "Careerwill / CloudFront"
        cid = resolved_url.split("/")[-2]
        resolved_url = f"https://d26g5bnklkwsh4.cloudfront.net/{cid}/master.m3u8"

    # Format Name & Captions
    clean_name = re.sub(r'[\\/*?:"<>|]', '', raw_name).strip()[:65]
    if not clean_name:
        clean_name = "Video_Download"
    filename_base = f"001) {clean_name}"

    mr_suffix = f" {caption_extra}" if caption_extra and caption_extra.lower() != "default" else ""
    caption_video = f'**[ 🎥 ] Vid_ID:** 001.** {clean_name}{mr_suffix}.mkv\n✉️ **Title:** `{clean_name}`\n⚡ **Type:** `{media_type}`'
    caption_doc = f'**[ 📁 ] Doc_ID:** 001. {clean_name}{mr_suffix}\n✉️ **Title:** `{clean_name}`'

    # Handle direct PDFs / documents
    if ".pdf" in resolved_url.lower() or (urlparse(resolved_url).path.lower().endswith(('.pdf', '.epub', '.zip')) and "youtu" not in resolved_url):
        try:
            await status_msg.edit(f"📥 **Downloading Document:** `{clean_name}`...")
            ka = await helper.download(resolved_url, filename_base)
            await helper.send_doc(bot, m, caption_doc, ka, caption_doc, status_msg, 1, clean_name)
            await status_msg.delete(True)
            await m.reply_text("✅ **Document Downloaded & Uploaded Successfully!**")
            return
        except Exception as e:
            await status_msg.edit(f"❌ **Document download failed:**\n`{str(e)}`")
            return

    # Check quality formatting for yt-dlp
    if raw_q and raw_q.lower() != "best" and raw_q.lower() != "un":
        ytf = f"b[height<={raw_q}]/bv[height<={raw_q}]+ba/b/bv+ba"
    else:
        ytf = "b/bv+ba"

    extra_headers = ""
    if is_classplus_url(resolved_url) or "classplusapp" in resolved_url or "media-cdn" in resolved_url:
        extra_headers = ' --add-header "Referer: https://web.classplusapp.com/" --add-header "Origin: https://web.classplusapp.com"'

    if "jw-prod" in resolved_url:
        cmd = f'yt-dlp{extra_headers} -o "{filename_base}.mp4" "{resolved_url}"'
    else:
        cmd = f'yt-dlp{extra_headers} -f "{ytf}" "{resolved_url}" -o "{filename_base}.mp4"'

    show_text = (
        f"❊⟱ **Downloading Stream** ⟱❊\n\n"
        f"📝 **Name:** `{clean_name}`\n"
        f"⌨ **Quality:** `{raw_q}`\n"
        f"🏷️ **Type:** `{media_type}`\n"
        f"🔑 **DRM Keys:** `{len(cp_keys)} keys detected`\n\n"
        f"🔗 **URL:** `{resolved_url[:120]}...`"
    )
    await status_msg.edit(show_text)

    # Use N_m3u8DL-RE for M3U8, MPD, DRM (with keys), and Classplus/Testbook streams
    use_n_m3u8dl = (
        bool(cp_keys)
        or ".m3u8" in resolved_url.lower()
        or ".mpd" in resolved_url.lower()
        or is_classplus_url(resolved_url)
        or "classplusapp" in resolved_url.lower()
        or "media-cdn" in resolved_url.lower()
        or "testbook" in resolved_url.lower()
        or "playlist" in resolved_url.lower()
    ) and "youtu" not in resolved_url.lower()

    try:
        if use_n_m3u8dl:
            res_file = await helper.download_drm_mpd(resolved_url, filename_base, keys=cp_keys, quality=raw_q)
        else:
            res_file = await helper.download_video(resolved_url, cmd, filename_base)

        await helper.send_vid(bot, m, caption_video, res_file, thumb, filename_base, status_msg)
        await m.reply_text("✅ **Successfully Downloaded and Uploaded!**")
    except Exception as e:
        await m.reply_text(
            f"⚠️ **Downloading Interrupted:**\n`{str(e)}`\n\n"
            f"📝 **Name:** `{clean_name}`\n"
            f"🔗 **Link:** `{resolved_url[:120]}`"
        )


@bot.on_message(filters.command(["cp", "classplus"]))
async def classplus_wizard_handler(bot: Client, m: Message):
    """Interactive wizard specifically for Classplus streams and contentHashId."""
    # Step 1: Token
    editable = await m.reply_text(
        "**⚡ ᴄʟᴀssᴘʟᴜs ᴠɪᴅᴇᴏ ᴅᴏᴡɴʟᴏᴀᴅᴇʀ ⚡**\n\n"
        "🔑 **Please send your Classplus Working Token (x-access-token):**\n\n"
        "*(If no token required or public video, send `no`)*"
    )
    input_token: Message = await bot.listen(editable.chat.id)
    raw_token = input_token.text.strip()
    await input_token.delete(True)

    # Step 2: Stream URL or contentHashId
    await editable.edit(
        "🔗 **Now please send Classplus Stream URL or contentHashId:**\n\n"
        "*(e.g., https://media-cdn.classplusapp.com/drm/... or raw contentHashId)*"
    )
    input_url: Message = await bot.listen(editable.chat.id)
    raw_url = input_url.text.strip()
    await input_url.delete(True)

    # Step 3: Video / Batch Name
    await editable.edit("📝 **Now please send your Video / Batch Name:**")
    input_name: Message = await bot.listen(editable.chat.id)
    raw_name = input_name.text.strip()
    await input_name.delete(True)

    # Step 4: Quality
    await editable.edit(Ashu.Q1_TEXT)
    input_q: Message = await bot.listen(editable.chat.id)
    raw_q = input_q.text.strip()
    await input_q.delete(True)

    # Step 5: Caption
    await editable.edit(Ashu.C1_TEXT)
    input_c: Message = await bot.listen(editable.chat.id)
    raw_c = input_c.text.strip()
    await input_c.delete(True)

    # Step 6: Thumbnail
    await editable.edit(Ashu.T1_TEXT)
    input_t: Message = await bot.listen(editable.chat.id)
    raw_t = input_t.text.strip()
    await input_t.delete(True)
    await editable.delete()

    thumb = raw_t
    if thumb.startswith("http://") or thumb.startswith("https://"):
        getstatusoutput(f"wget '{thumb}' -O 'thumb.jpg'")
        thumb = "thumb.jpg"
    else:
        thumb = "no"

    await process_single_video(
        bot=bot,
        m=m,
        raw_url=raw_url,
        raw_name=raw_name,
        raw_q=raw_q,
        token=raw_token,
        thumb=thumb,
        caption_extra=raw_c
    )


async def handle_direct_link(bot: Client, m: Message, raw_url: str):
    """Handles any direct URL pasted into chat automatically without command."""
    clean_url, _ = helper.extract_keys_from_url_string(raw_url)
    
    # Check if token is required (Classplus or PW)
    token = "no"
    editable = await m.reply_text(
        f"🎯 **Link Detected!**\n`{clean_url[:90]}...`\n\n"
        f"🔑 **Enter Working Token (Classplus / PW), or send `no`:**"
    )
    input_token: Message = await bot.listen(editable.chat.id)
    token = input_token.text.strip()
    await input_token.delete(True)

    # Ask for Quality
    await editable.edit(Ashu.Q1_TEXT)
    input_q: Message = await bot.listen(editable.chat.id)
    raw_q = input_q.text.strip()
    await input_q.delete(True)

    # Ask for Video Name
    default_title = "Video"
    try:
        path = urlparse(clean_url).path
        base = os.path.basename(path)
        default_title = os.path.splitext(base)[0] or "Video"
    except Exception:
        pass

    await editable.edit(f"📝 **Send Video Name (or send `default` for `{default_title}`):**")
    input_name: Message = await bot.listen(editable.chat.id)
    raw_name = input_name.text.strip()
    if raw_name.lower() == "default":
        raw_name = default_title
    await input_name.delete(True)

    # Ask for Caption
    await editable.edit(Ashu.C1_TEXT)
    input_c: Message = await bot.listen(editable.chat.id)
    raw_c = input_c.text.strip()
    await input_c.delete(True)

    # Ask for Thumbnail
    await editable.edit(Ashu.T1_TEXT)
    input_t: Message = await bot.listen(editable.chat.id)
    raw_t = input_t.text.strip()
    await input_t.delete(True)
    await editable.delete()

    thumb = raw_t
    if thumb.startswith("http://") or thumb.startswith("https://"):
        getstatusoutput(f"wget '{thumb}' -O 'thumb.jpg'")
        thumb = "thumb.jpg"
    else:
        thumb = "no"

    await process_single_video(
        bot=bot,
        m=m,
        raw_url=raw_url,
        raw_name=raw_name,
        raw_q=raw_q,
        token=token,
        thumb=thumb,
        caption_extra=raw_c
    )


@bot.on_message(filters.command(["dl", "download"]))
async def download_command_handler(bot: Client, m: Message):
    """Command /dl or /download <url>."""
    parts = m.text.split(None, 1)
    if len(parts) > 1:
        raw_url = parts[1].strip()
        await handle_direct_link(bot, m, raw_url)
    else:
        editable = await m.reply_text("🔗 **Please send the video/stream URL to download:**")
        input_url: Message = await bot.listen(editable.chat.id)
        raw_url = input_url.text.strip()
        await input_url.delete(True)
        await editable.delete()
        await handle_direct_link(bot, m, raw_url)


async def handle_batch_txt(bot: Client, m: Message, file_path: str):
    """Processes a batch .txt file containing links and names."""
    editable = await m.reply_text("🔍 **Analyzing .txt file...**")

    try:
        with open(file_path, "r", encoding="utf-8", errors="ignore") as f:
            lines = f.read().splitlines()
        os.remove(file_path)
    except Exception as e:
        await editable.edit(f"❌ **Invalid file or cannot read:**\n`{e}`")
        return

    items = []
    for line in lines:
        title, url = helper.parse_txt_line(line)
        if url:
            items.append((title, url))

    if not items:
        await editable.edit("❌ **No valid links found in the .txt file!**")
        return

    # 1. Starting Index
    await editable.edit(
        f"📋 **Found {len(items)} Links in .txt file!**\n\n"
        f"🔢 **Send the number from where you want to start downloading:**\n"
        f"*(Default is `1`)*"
    )
    input0: Message = await bot.listen(editable.chat.id)
    raw_start = input0.text.strip()
    await input0.delete(True)
    try:
        start_idx = int(raw_start)
        if start_idx < 1 or start_idx > len(items):
            start_idx = 1
    except Exception:
        start_idx = 1

    # 2. Batch Name
    await editable.edit("📝 **Please send your Batch Name:**")
    input1: Message = await bot.listen(editable.chat.id)
    batch_name = input1.text.strip()
    await input1.delete(True)

    # 3. Quality
    await editable.edit(Ashu.Q1_TEXT)
    input2: Message = await bot.listen(editable.chat.id)
    raw_q = input2.text.strip()
    await input2.delete(True)

    # 4. Caption
    await editable.edit(Ashu.C1_TEXT)
    input3: Message = await bot.listen(editable.chat.id)
    raw_c = input3.text.strip()
    await input3.delete(True)
    mr_suffix = f" {raw_c}" if raw_c and raw_c.lower() != "default" and raw_c != "Robin" else ""

    # 5. Token for Classplus / PW
    await editable.edit("🔑 **Enter Your PW/Classplus Working Token (or send `no`):**")
    input4: Message = await bot.listen(editable.chat.id)
    working_token = input4.text.strip()
    await input4.delete(True)

    # 6. Thumbnail
    await editable.edit(Ashu.T1_TEXT)
    input6: Message = await bot.listen(editable.chat.id)
    thumb_input = input6.text.strip()
    await input6.delete(True)
    await editable.delete()

    thumb = thumb_input
    if thumb.startswith("http://") or thumb.startswith("https://"):
        getstatusoutput(f"wget '{thumb}' -O 'thumb.jpg'")
        thumb = "thumb.jpg"
    else:
        thumb = "no"

    count = start_idx
    success_count = 0
    fail_count = 0

    for i in range(count - 1, len(items)):
        raw_title, raw_link = items[i]
        clean_url, manual_keys = helper.extract_keys_from_url_string(raw_link)
        url = clean_url
        cp_keys = list(manual_keys)
        media_type = "Stream / Video"

        # 1. Drive
        if "drive.google.com" in url or "file/d/" in url:
            url = url.replace("file/d/", "uc?export=download&id=").replace("/view?usp=sharing", "").replace("/view", "")
            media_type = "Google Drive"

        # 2. VisionIAS
        elif "visionias" in url:
            media_type = "VisionIAS"
            try:
                async with ClientSession() as session:
                    headers = {
                        'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
                        'Referer': 'http://www.visionias.in/',
                        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
                    }
                    async with session.get(url, headers=headers) as resp:
                        text = await resp.text()
                        m3u8_m = re.search(r'(https://[^\s"\']+playlist\.m3u8[^\s"\']*)', text)
                        if m3u8_m:
                            url = m3u8_m.group(1)
            except Exception as e:
                logger.warning(f"VisionIAS playlist fetch error: {e}")

        # 3. Classplus
        elif is_classplus_url(url) or 'contenthashid' in url.lower() or 'contenthashidl' in url.lower() or extract_content_id(url):
            media_type = "Classplus"
            if working_token.lower() != "no":
                sign_res = sign_classplus_url(url, token=working_token)
                if sign_res["success"]:
                    url = sign_res["url"]
                    cp_keys.extend(sign_res.get("keys", []))
                    media_type = sign_res.get("media_type", "Classplus Video")
                else:
                    await m.reply_text(f"⚠️ **Classplus Sign Error on item {count}:** `{sign_res.get('error')}`\nSkipping: `{raw_title}`")
                    fail_count += 1
                    count += 1
                    continue
            else:
                # Attempt signing without token (for public previews)
                sign_res = sign_classplus_url(url, token=None)
                if sign_res["success"]:
                    url = sign_res["url"]
                    cp_keys.extend(sign_res.get("keys", []))

        # 4. PW
        elif any(x in url for x in ["d1d34p8vz63oiq", "sec1.pw.live", "pw.live", "penpencil"]):
            media_type = "PhysicsWallah"
            if working_token.lower() != "no":
                encoded_url = quote(url, safe='')
                url = f"https://anonymouspwplayer-907e62cf4891.herokuapp.com/pw?url={encoded_url}&token={working_token}"

        # 5. Careerwill
        elif '/master.mpd' in url and "cloudfront.net" in url:
            media_type = "Careerwill"
            cid = url.split("/")[-2]
            url = f"https://d26g5bnklkwsh4.cloudfront.net/{cid}/master.m3u8"

        clean_title = re.sub(r'[\\/*?:"<>|]', '', raw_title).strip()[:65]
        if not clean_title:
            clean_title = f"Lecture_{str(count).zfill(3)}"
        name = f"{str(count).zfill(3)}) {clean_title}"

        cc = f'**[ 🎥 ] Vid_ID:** {str(count).zfill(3)}.** {clean_title}{mr_suffix}.mkv\n✉️ **Batch:** `{batch_name}`'
        cc1 = f'**[ 📁 ] Doc_ID:** {str(count).zfill(3)}. {clean_title}{mr_suffix}\n✉️ **Batch:** `{batch_name}`'

        # Handling PDFs / Docs
        if ".pdf" in url.lower() or (urlparse(url).path.lower().endswith(('.pdf', '.epub', '.zip')) and "youtu" not in url):
            try:
                ka = await helper.download(url, name)
                await bot.send_document(chat_id=m.chat.id, document=ka, caption=cc1)
                count += 1
                success_count += 1
                if os.path.isfile(ka):
                    os.remove(ka)
                await asyncio.sleep(1)
            except FloodWait as e:
                await asyncio.sleep(e.value)
                continue
            except Exception as e:
                await m.reply_text(f"⚠️ **Doc Download Error ({name}):** `{e}`")
                fail_count += 1
                count += 1
                continue
            continue

        # Handling Videos
        if raw_q and raw_q.lower() != "best" and raw_q.lower() != "un":
            ytf = f"b[height<={raw_q}]/bv[height<={raw_q}]+ba/b/bv+ba"
        else:
            ytf = "b/bv+ba"

        extra_headers = ""
        if is_classplus_url(url) or "classplusapp" in url or "media-cdn" in url or "testbook" in url:
            extra_headers = ' --add-header "Referer: https://web.classplusapp.com/" --add-header "Origin: https://web.classplusapp.com"'

        if "jw-prod" in url:
            cmd = f'yt-dlp{extra_headers} -o "{name}.mp4" "{url}"'
        else:
            cmd = f'yt-dlp{extra_headers} -f "{ytf}" "{url}" -o "{name}.mp4"'

        show_text = (
            f"❊⟱ **Downloading Batch Item [{count}/{len(items)}]** ⟱❊\n\n"
            f"📝 **Name:** `{name}`\n"
            f"⌨ **Quality:** `{raw_q}`\n"
            f"🏷️ **Type:** `{media_type}`\n"
            f"🔗 **URL:** `{url[:100]}...`"
        )
        prog = await m.reply_text(show_text)

        use_n_m3u8dl = (
            bool(cp_keys)
            or ".m3u8" in url.lower()
            or ".mpd" in url.lower()
            or is_classplus_url(url)
            or "classplusapp" in url.lower()
            or "media-cdn" in url.lower()
            or "testbook" in url.lower()
            or "playlist" in url.lower()
        ) and "youtu" not in url.lower()

        try:
            if use_n_m3u8dl:
                res_file = await helper.download_drm_mpd(url, name, keys=cp_keys, quality=raw_q)
            else:
                res_file = await helper.download_video(url, cmd, name)

            await helper.send_vid(bot, m, cc, res_file, thumb, name, prog)
            count += 1
            success_count += 1
            await asyncio.sleep(1)
        except FloodWait as e:
            await asyncio.sleep(e.value)
            continue
        except Exception as e:
            try:
                await prog.delete(True)
            except Exception:
                pass
            await m.reply_text(f"⚠️ **Error on {name}:**\n`{str(e)}`\n\nContinuing with next video...")
            fail_count += 1
            count += 1
            continue

    await m.reply_text(
        f"✅ **Batch Processing Completed!**\n\n"
        f"📊 **Total Processed:** `{len(items)}`\n"
        f"✨ **Successful:** `{success_count}`\n"
        f"❌ **Failed/Skipped:** `{fail_count}`"
    )


@bot.on_message(filters.command(["upload"]))
async def upload_command_handler(bot: Client, m: Message):
    """Command /upload asking user to send .txt file."""
    editable = await m.reply_text("📂 **Please send your .txt file with video links:**")
    input_file: Message = await bot.listen(editable.chat.id)
    if not input_file.document or not input_file.document.file_name.endswith(".txt"):
        await input_file.delete(True)
        await editable.edit("❌ **Invalid file! Please upload a valid `.txt` file.**")
        return

    x = await input_file.download()
    await input_file.delete(True)
    await editable.delete()
    await handle_batch_txt(bot, m, x)


@bot.on_message(filters.document)
async def auto_document_handler(bot: Client, m: Message):
    """Automatically detects when a user uploads a .txt file without needing /upload!"""
    if m.caption and m.caption.startswith("/"):
        return
    if m.document and m.document.file_name and m.document.file_name.lower().endswith(".txt"):
        status_msg = await m.reply_text("📄 **Detected .txt batch file! Initializing batch downloader...**")
        x = await m.download()
        await status_msg.delete(True)
        await handle_batch_txt(bot, m, x)


@bot.on_message(filters.text)
async def auto_link_handler(bot: Client, m: Message):
    """Automatically detects when a user sends any stream/video URL directly in chat!"""
    if not m.text or m.text.startswith("/"):
        return
    text = m.text.strip()
    
    # Check if text contains URL or Classplus contentHashId
    has_url = "http://" in text or "https://" in text
    is_cp_hash = (
        ("contenthashid" in text.lower() or "contenthashidl" in text.lower() or extract_content_id(text))
        and len(text) > 10
    )

    if has_url or is_cp_hash:
        await handle_direct_link(bot, m, text)
    else:
        # User sent a random text message
        await m.reply_text(
            "👋 **Hi! Send me any Video/Stream URL or upload a `.txt` file to start downloading!**\n\n"
            "Use `/help` to see all supported platforms & formats."
        )


async def main():
    if WEBHOOK:
        app = await web_server()
        runner = web.AppRunner(app)
        await runner.setup()
        site = web.TCPSite(runner, "0.0.0.0", PORT)
        await site.start()
        print(f"[Web Server] Started HTTP server on port {PORT} for Render uptime")


if __name__ == "__main__":
    print("""
    ========================================================
       🚀 ULTIMATE VIDEO & STREAM DOWNLOADER BOT STARTED 🚀
       Supported: YouTube, Classplus DRM, PW, VisionIAS,
                  Careerwill, M3U8, MPD, MP4, Batch .txt
    ========================================================
    """)

    async def start_bot():
        await bot.start()
        print("[Telegram Bot] Connected to Telegram API successfully!")

    async def start_web():
        await main()

    loop = asyncio.get_event_loop()
    try:
        loop.create_task(start_bot())
        loop.create_task(start_web())
        loop.run_forever()
    except KeyboardInterrupt:
        pass
    finally:
        loop.stop()
