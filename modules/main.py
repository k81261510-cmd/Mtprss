import os
import re
import sys
import json
import time
import asyncio
import requests
import subprocess

import core as helper
from utils import progress_bar
from vars import API_ID, API_HASH, BOT_TOKEN, WEBHOOK, PORT
from aiohttp import ClientSession
from pyromod import listen
from subprocess import getstatusoutput
from aiohttp import web

from pyrogram import Client, filters
from pyrogram.types import Message
from pyrogram.errors import FloodWait
from pyrogram.errors.exceptions.bad_request_400 import StickerEmojiInvalid
from pyrogram.types.messages_and_media import message
from pyrogram.types import InlineKeyboardButton, InlineKeyboardMarkup
from style import Ashu 
from classplus import is_classplus_url, sign_classplus_url, extract_content_id


# Initialize the bot
bot = Client(
    "bot",
    api_id=API_ID,
    api_hash=API_HASH,
    bot_token=BOT_TOKEN
)

# Define aiohttp routes
routes = web.RouteTableDef()

@routes.get("/", allow_head=True)
async def root_route_handler(request):
    return web.json_response("https://github.com/AshutoshGoswami24")

async def web_server():
    web_app = web.Application(client_max_size=30000000)
    web_app.add_routes(routes)
    return web_app

@bot.on_message(filters.command(["start"]))
async def account_login(bot: Client, m: Message):
    await m.reply_text(
       Ashu.START_TEXT, reply_markup=InlineKeyboardMarkup(
            [
                    [
                    InlineKeyboardButton("✜ ᴀsʜᴜᴛᴏsʜ ɢᴏsᴡᴀᴍɪ 𝟸𝟺 ✜" ,url="https://t.me/AshutoshGoswami24") ],
                    [
                    InlineKeyboardButton("🦋 𝐅𝐨𝐥𝐥𝐨𝐰 𝐌𝐞 🦋" ,url="https://t.me/AshuSupport") ]                               
            ]))
@bot.on_message(filters.command("stop"))
async def restart_handler(_, m):
    await m.reply_text("♦ 𝐒𝐭𝐨𝐩𝐩𝐞𝐭 ♦", True)
    os.execl(sys.executable, sys.executable, *sys.argv)

@bot.on_message(filters.command(["cp", "classplus"]))
async def classplus_download_handler(bot: Client, m: Message):
    # Step 1: Token
    editable = await m.reply_text(
        "**⚡ ᴄʟᴀssᴘʟᴜs ᴠɪᴅᴇᴏ ᴅᴏᴡɴʟᴏᴀᴅᴇʀ ⚡**\n\n"
        "🔑 **Please send your Classplus Working Token (x-access-token):**\n\n"
        "*(If no token required, send `no`)*"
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

    # Step 3: Batch / Video Name
    await editable.edit("📝 **Now please send your Video / Batch Name:**")
    input_name: Message = await bot.listen(editable.chat.id)
    raw_name = input_name.text.strip()
    await input_name.delete(True)

    # Step 4: Quality
    await editable.edit(Ashu.Q1_TEXT)
    input_q: Message = await bot.listen(editable.chat.id)
    raw_q = input_q.text.strip()
    await input_q.delete(True)
    if raw_q == "144":
        res = "256x144"
    elif raw_q == "240":
        res = "426x240"
    elif raw_q == "360":
        res = "640x360"
    elif raw_q == "480":
        res = "854x480"
    elif raw_q == "720":
        res = "1280x720"
    elif raw_q == "1080":
        res = "1920x1080"
    else:
        res = "UN"

    # Step 5: Caption
    await editable.edit(Ashu.C1_TEXT)
    input_c: Message = await bot.listen(editable.chat.id)
    raw_c = input_c.text.strip()
    await input_c.delete(True)
    MR = f"️ ⁪⁬⁮⁮⁮" if raw_c == 'Robin' else raw_c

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

    status_msg = await m.reply_text("🔄 **Signing Classplus URL with Token & contentHashId...**")

    sign_res = sign_classplus_url(raw_url, token=raw_token)
    if not sign_res["success"]:
        await status_msg.edit(f"❌ **Classplus API Signing Failed:**\n`{sign_res.get('error', 'Unknown error')}`")
        return

    resolved_url = sign_res["url"]
    keys = sign_res.get("keys", [])
    media_type = sign_res.get("media_type", "ClassPlus Video")

    clean_name = raw_name.replace("\t", "").replace(":", "").replace("/", "").replace("+", "").replace("#", "").replace("|", "").replace("@", "").replace("*", "").replace(".", "").strip()[:60]
    filename_base = f"001) {clean_name}"
    caption = f'**[ 🎥 ] Vid_ID:** 001.** {clean_name}{MR}.mkv\n✉️ 𝐁𝐚𝐭𝐜𝐡 » **{raw_name}**\n⚡ **Type:** {media_type}'

    header_args = ' --add-header "Referer: https://web.classplusapp.com/" --add-header "Origin: https://web.classplusapp.com"'

    if raw_q != "UN":
        ytf = f"b[height<={raw_q}]/bv[height<={raw_q}]+ba/b/bv+ba"
    else:
        ytf = "b/bv+ba"

    if "jw-prod" in resolved_url:
        cmd = f'yt-dlp{header_args} -o "{filename_base}.mp4" "{resolved_url}"'
    else:
        cmd = f'yt-dlp{header_args} -f "{ytf}" "{resolved_url}" -o "{filename_base}.mp4"'

    Show = f"❊⟱ 𝐃𝐨𝐰𝐧𝐥𝐨𝐚𝐝𝐢𝐧𝐠 ⟱❊ »\n\n📝 𝐍𝐚𝐦𝐞 » `{filename_base}\n⌨ 𝐐𝐮𝐚𝐥𝐢𝐭𝐲 » {raw_q}`\n🏷️ **Type:** `{media_type}`\n\n**🔗 𝐔𝐑𝐋 »** `{resolved_url}`"
    await status_msg.edit(Show)

    try:
        if keys or ".mpd" in resolved_url.lower() or ".m3u8" in resolved_url.lower() or is_classplus_url(resolved_url):
            res_file = await helper.download_drm_mpd(resolved_url, filename_base, keys=keys, quality=raw_q)
        else:
            res_file = await helper.download_video(resolved_url, cmd, filename_base)
        await status_msg.delete(True)
        await helper.send_vid(bot, m, caption, res_file, thumb, filename_base, status_msg)
        await m.reply_text("✅ 𝐒𝐮𝐜𝐜𝐞𝐬𝐬𝐟𝐮𝐥𝐥𝐲 𝐃𝐨𝐧𝐞")
    except Exception as e:
        await m.reply_text(f"⌘ 𝐃𝐨𝐰𝐧𝐥𝐨𝐚𝐝𝐢𝐧𝐠 𝐈𝐧𝐭𝐞𝐫𝐫𝐮𝐩𝐭𝐞𝐝:\n{str(e)}\n⌘ 𝐍𝐚𝐦𝐞 » {filename_base}\n⌘ 𝐋𝐢𝐧𝐤 » `{resolved_url}`")

@bot.on_message(filters.command(["upload"]))
async def account_login(bot: Client, m: Message):
    editable = await m.reply_text('sᴇɴᴅ ᴍᴇ .ᴛxᴛ ғɪʟᴇ  ⏍')
    input: Message = await bot.listen(editable.chat.id)
    x = await input.download()
    await input.delete(True)

    path = f"./downloads/{m.chat.id}"

    try:
       with open(x, "r") as f:
           content = f.read()
       content = content.split("\n")
       links = []
       for i in content:
           if i.strip():
               links.append(i.split("://", 1))
       os.remove(x)
    except:
           await m.reply_text("∝ 𝐈𝐧𝐯𝐚𝐥𝐢𝐝 𝐟𝐢𝐥𝐞 𝐢𝐧𝐩𝐮𝐭.")
           os.remove(x)
           return
    
   
    await editable.edit(f"ɪɴ ᴛxᴛ ғɪʟᴇ ᴛɪᴛʟᴇ ʟɪɴᴋ 🔗** **{len(links)}**\n\nsᴇɴᴅ ғʀᴏᴍ  ᴡʜᴇʀᴇ ʏᴏᴜ ᴡᴀɴᴛ ᴛᴏ ᴅᴏᴡɴʟᴏᴀᴅ ɪɴɪᴛᴀʟ ɪs `1`")
    input0: Message = await bot.listen(editable.chat.id)
    raw_text = input0.text
    await input0.delete(True)

    await editable.edit("∝ 𝐍𝐨𝐰 𝐏𝐥𝐞𝐚𝐬𝐞 𝐒𝐞𝐧𝐝 𝐌𝐞 𝐘𝐨𝐮𝐫 𝐁𝐚𝐭𝐜𝐡 𝐍𝐚𝐦𝐞")
    input1: Message = await bot.listen(editable.chat.id)
    raw_text0 = input1.text
    await input1.delete(True)
    

    await editable.edit(Ashu.Q1_TEXT)
    input2: Message = await bot.listen(editable.chat.id)
    raw_text2 = input2.text
    await input2.delete(True)
    try:
        if raw_text2 == "144":
            res = "256x144"
        elif raw_text2 == "240":
            res = "426x240"
        elif raw_text2 == "360":
            res = "640x360"
        elif raw_text2 == "480":
            res = "854x480"
        elif raw_text2 == "720":
            res = "1280x720"
        elif raw_text2 == "1080":
            res = "1920x1080" 
        else: 
            res = "UN"
    except Exception:
            res = "UN"
    
    await editable.edit(Ashu.C1_TEXT)
    input3: Message = await bot.listen(editable.chat.id)
    raw_text3 = input3.text
    await input3.delete(True)
    highlighter  = f"️ ⁪⁬⁮⁮⁮"
    if raw_text3 == 'Robin':
        MR = highlighter 
    else:
        MR = raw_text3

    # ========== NEW: Token input for PW/ClassPlus (as per new.py) ==========
    await editable.edit("**Enter Your PW/Classplus Working Token\n\nOtherwise Send No**")
    input4: Message = await bot.listen(editable.chat.id)
    working_token = input4.text
    await input4.delete(True)
    # ====================================================================

    await editable.edit(Ashu.T1_TEXT)
    input6 = message = await bot.listen(editable.chat.id)
    raw_text6 = input6.text
    await input6.delete(True)
    await editable.delete()

    thumb = input6.text
    if thumb.startswith("http://") or thumb.startswith("https://"):
        getstatusoutput(f"wget '{thumb}' -O 'thumb.jpg'")
        thumb = "thumb.jpg"
    else:
        thumb == "no"

    if len(links) == 1:
        count = 1
    else:
        count = int(raw_text)

    try:
        for i in range(count - 1, len(links)):
            cp_keys = []
            V = links[i][1].replace("file/d/","uc?export=download&id=").replace("www.youtube-nocookie.com/embed", "youtu.be").replace("?modestbranding=1", "").replace("/view?usp=sharing","") # .replace("mpd","m3u8")
            url = "https://" + V

            if "visionias" in url:
                async with ClientSession() as session:
                    async with session.get(url, headers={'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,image/apng,*/*;q=0.8,application/signed-exchange;v=b3;q=0.9', 'Accept-Language': 'en-US,en;q=0.9', 'Cache-Control': 'no-cache', 'Connection': 'keep-alive', 'Pragma': 'no-cache', 'Referer': 'http://www.visionias.in/', 'Sec-Fetch-Dest': 'iframe', 'Sec-Fetch-Mode': 'navigate', 'Sec-Fetch-Site': 'cross-site', 'Upgrade-Insecure-Requests': '1', 'User-Agent': 'Mozilla/5.0 (Linux; Android 12; RMX2121) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/107.0.0.0 Mobile Safari/537.36', 'sec-ch-ua': '"Chromium";v="107", "Not=A?Brand";v="24"', 'sec-ch-ua-mobile': '?1', 'sec-ch-ua-platform': '"Android"',}) as resp:
                        text = await resp.text()
                        url = re.search(r"(https://.*?playlist.m3u8.*?)\"", text).group(1)

            # ========== NEW: ClassPlus / contentHashId logic ==========
            elif is_classplus_url(url) or 'contenthashid' in url.lower() or 'contenthashidl' in url.lower():
                if working_token.lower() == "no":
                    await m.reply_text(f"⚠️ Token required, skipping: {links[i][0]}")
                    continue

                sign_res = sign_classplus_url(url, token=working_token)
                if not sign_res["success"]:
                    await m.reply_text(f"❌ ClassPlus API error: {sign_res.get('error', 'Failed to resolve URL')}")
                    continue

                url = sign_res["url"]
                cp_keys = sign_res.get("keys", [])
            # =========================================================

            # ========== NEW: PW logic (from new.py) with fixed double '?' ==========
            elif "d1d34p8vz63oiq" in url or "sec1.pw.live" in url:
                if working_token.lower() == "no":
                    await m.reply_text(f"⚠️ Token required, skipping: {links[i][0]}")
                    continue
                from urllib.parse import quote
                encoded_url = quote(url, safe='')
                url = f"https://anonymouspwplayer-907e62cf4891.herokuapp.com/pw?url={encoded_url}&token={working_token}"
            # =========================================================================

            elif '/master.mpd' in url:
                id =  url.split("/")[-2]
                url =  "https://d26g5bnklkwsh4.cloudfront.net/" + id + "/master.m3u8"

            name1 = links[i][0].replace("\t", "").replace(":", "").replace("/", "").replace("+", "").replace("#", "").replace("|", "").replace("@", "").replace("*", "").replace(".", "").replace("https", "").replace("http", "").strip()
            name = f'{str(count).zfill(3)}) {name1[:60]}'

            if "youtu" in url:
                ytf = f"b[height<={raw_text2}][ext=mp4]/bv[height<={raw_text2}][ext=mp4]+ba[ext=m4a]/b[ext=mp4]"
            else:
                ytf = f"b[height<={raw_text2}]/bv[height<={raw_text2}]+ba/b/bv+ba"

            extra_headers = ""
            if is_classplus_url(url) or "classplusapp" in url or "media-cdn" in url or "testbook" in url:
                extra_headers = ' --add-header "Referer: https://web.classplusapp.com/" --add-header "Origin: https://web.classplusapp.com"'

            if "jw-prod" in url:
                cmd = f'yt-dlp{extra_headers} -o "{name}.mp4" "{url}"'
            else:
                cmd = f'yt-dlp{extra_headers} -f "{ytf}" "{url}" -o "{name}.mp4"'

            try:  
                
                cc = f'**[ 🎥 ] Vid_ID:** {str(count).zfill(3)}.** {name1}{MR}.mkv\n✉️ 𝐁𝐚𝐭𝐜𝐡 » **{raw_text0}**'
                cc1 = f'**[ 📁 ] Pdf_ID:** {str(count).zfill(3)}. {name1}{MR}.pdf \n✉️ 𝐁𝐚𝐭𝐜𝐡 » **{raw_text0}**'
                if "drive" in url:
                    try:
                        ka = await helper.download(url, name)
                        copy = await bot.send_document(chat_id=m.chat.id,document=ka, caption=cc1)
                        count+=1
                        os.remove(ka)
                        time.sleep(1)
                    except FloodWait as e:
                        await m.reply_text(str(e))
                        time.sleep(e.x)
                        continue
                
                elif ".pdf" in url:
                    try:
                        cmd = f'yt-dlp -o "{name}.pdf" "{url}"'
                        download_cmd = f"{cmd} -R 25 --fragment-retries 25"
                        os.system(download_cmd)
                        copy = await bot.send_document(chat_id=m.chat.id, document=f'{name}.pdf', caption=cc1)
                        count += 1
                        os.remove(f'{name}.pdf')
                    except FloodWait as e:
                        await m.reply_text(str(e))
                        time.sleep(e.x)
                        continue
                else:
                    Show = f"❊⟱ 𝐃𝐨𝐰𝐧𝐥𝐨𝐚𝐝𝐢𝐧𝐠 ⟱❊ »\n\n📝 𝐍𝐚𝐦𝐞 » `{name}\n⌨ 𝐐𝐮𝐥𝐢𝐭𝐲 » {raw_text2}`\n\n**🔗 𝐔𝐑𝐋 »** `{url}`"
                    prog = await m.reply_text(Show)

                    # Use N_m3u8DL-RE for M3U8, MPD, DRM (with keys), and Classplus/Testbook streams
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

                    if use_n_m3u8dl:
                        res_file = await helper.download_drm_mpd(url, name, keys=cp_keys, quality=raw_text2)
                    else:
                        res_file = await helper.download_video(url, cmd, name)

                    filename = res_file
                    await helper.send_vid(bot, m, cc, filename, thumb, name, prog)
                    count += 1
                    time.sleep(1)

            except Exception as e:
                await m.reply_text(
                    f"⌘ 𝐃𝐨𝐰𝐧𝐥𝐨𝐚𝐝𝐢𝐧𝐠 𝐈𝐧𝐭𝐞𝐫𝐮𝐩𝐭𝐞𝐝\n{str(e)}\n⌘ 𝐍𝐚𝐦𝐞 » {name}\n⌘ 𝐋𝐢𝐧𝐤 » `{url}`"
                )
                continue

    except Exception as e:
        await m.reply_text(e)
    await m.reply_text("✅ 𝐒𝐮𝐜𝐜𝐞𝐬𝐬𝐟𝐮𝐥𝐥𝐲 𝐃𝐨𝐧𝐞")

async def main():
    if WEBHOOK:
        # Start the web server
        app = await web_server()
        runner = web.AppRunner(app)
        await runner.setup()
        site = web.TCPSite(runner, "0.0.0.0", PORT)
        await site.start()
        print(f"Web server started on port {PORT}")

if __name__ == "__main__":
    print("""
    █░█░█ █▀█ █▀█ █▀▄ █▀▀ █▀█ ▄▀█ █▀▀ ▀█▀     ▄▀█ █▀ █░█ █░█ ▀█▀ █▀█ █▀ █░█   
    ▀▄▀▄▀ █▄█ █▄█ █▄▀ █▄▄ █▀▄ █▀█ █▀░ ░█░     █▀█ ▄█ █▀█ █▄█ ░█░ █▄█ ▄█ █▀█ """)

    # Start the bot and web server concurrently
    async def start_bot():
        await bot.start()

    async def start_web():
        await main()

    loop = asyncio.get_event_loop()
    try:
        # Create tasks to run bot and web server concurrently
        loop.create_task(start_bot())
        loop.create_task(start_web())

        # Keep the main thread running until all tasks are complete
        loop.run_forever()
    except KeyboardInterrupt:
        pass
    finally:
        # Cleanup
        loop.stop()
                    
