class Ashu(object):
  
    START_TEXT = """✨ **ᴡᴇʟᴄᴏᴍᴇ ᴛᴏ ᴜʟᴛɪᴍᴀᴛᴇ ᴠɪᴅᴇᴏ ᴅᴏᴡɴʟᴏᴀᴅᴇʀ ʙᴏᴛ** ✨

I can download and stream almost **ANY** video or stream link, including:
🎬 **Social & Direct:** YouTube, M3U8 (HLS), MPD (DASH), Direct MP4/MKV, Google Drive
📚 **EdTech Platforms:** Classplus (DRM & Non-DRM), PhysicsWallah (PW), Careerwill, VisionIAS, AppX
📑 **Batch Downloads:** Process 100+ links sequentially from any `.txt` file!

✦ **How to Use:**
1️⃣ **Send a Link Directly:** Just paste any URL into chat!
2️⃣ **Send a .txt File:** Send any text file to start batch downloading.
3️⃣ `/upload` - Batch downloader wizard.
4️⃣ `/cp` or `/classplus` - Classplus DRM/NDRM wizard.
5️⃣ `/myplan` - Check your account status & remaining free limit.
6️⃣ `/help` - View complete guide and examples.
7️⃣ `/stop` - Cancel or restart bot."""

    HELP_TEXT = """📖 **ᴜʟᴛɪᴍᴀᴛᴇ ᴅᴏᴡɴʟᴏᴀᴅᴇʀ ɢᴜɪᴅᴇ**

🔹 **Free vs Paid Membership:**
• **Free Users:** Get **5 free video downloads**.
• **Paid Members:** Enjoy **Unlimited downloads** with no limits!
• Check your membership status anytime using `/myplan`.
• Contact Admin to purchase Paid Membership.

🔹 **Direct Link Download:**
Just send any video URL directly in chat! Supported:
• YouTube: `https://youtu.be/...`
• Classplus: Stream link, `contentHashId`, or testbook link
• Direct M3U8: `https://.../index.m3u8`
• Direct MPD / DRM: `https://.../manifest.mpd` (with auto or manual keys)
• PhysicsWallah (PW): `https://sec1.pw.live/...`
• Google Drive: `https://drive.google.com/file/d/...`
• Direct Videos & PDFs: `https://.../file.mp4` / `file.pdf`

🔹 **Batch .txt File Format:**
You can send a `.txt` file with lines formatted as:
`Title 1 : https://link1.m3u8`
`Title 2 : https://link2.mpd`
`https://link3.mp4`

🔹 **Classplus DRM:**
Use `/cp` or send a Classplus link. Provide your `x-access-token` (or `no` if public). Decryption keys are derived automatically using Widevine CDM.

🔹 **DRM MPD with Manual Keys:**
If you already have Widevine keys, you can send:
`https://.../manifest.mpd * <kid>:<key>`
or `https://.../manifest.mpd --key <kid>:<key>`"""

    Q1_TEXT = """<b>
❏ sᴇɴᴅ ǫᴜᴀʟɪᴛʏ ʏᴏᴜ ᴡᴀɴᴛ
➤ 𝟷𝟺𝟺ᴘ - sᴇɴᴅ `144`
➤ 𝟸𝟺𝟶ᴘ - sᴇɴᴅ `240`
➤ 𝟹𝟼𝟶ᴘ - sᴇɴᴅ `360`
➤ 𝟺𝟾𝟶ᴘ - sᴇɴᴅ `480`
➤ 𝟽𝟸𝟶ᴘ - sᴇɴᴅ `720`
➤ 𝟷𝟶𝟾𝟶ᴘ - sᴇɴᴅ `1080`
➤ ʙᴇsᴛ - sᴇɴᴅ `best`</b>"""

    C1_TEXT = """<b>
✏️ ɴᴏᴡ ᴇɴᴛᴇʀ ᴀ ᴄᴀᴘᴛɪᴏɴ ᴛᴏ ᴀᴅᴅ ᴄᴀᴘᴛɪᴏɴ ᴏɴ ʏᴏᴜʀ ᴜᴘʟᴏᴀᴅᴇᴅ ғɪʟᴇ
(ᴏʀ sᴇɴᴅ `default` ғᴏʀ sᴛᴀɴᴅᴀʀᴅ ᴄᴀᴘᴛɪᴏɴ)</b>"""

    T1_TEXT = """<b>🌄 ɴᴏᴡ sᴇɴᴅ ᴛʜᴇ ᴛʜᴜᴍʙ ᴜʀʟ
Eg » `https://graph.org/file/698599feb76711fa080f6.jpg`

ᴏʀ ɪғ ᴅᴏɴ'ᴛ ᴡᴀɴᴛ ᴛʜᴜᴍʙɴᴀɪʟ sᴇɴᴅ = `no`

ᴛᴏ ɢᴇɴᴇʀᴀᴛᴇ ᴛʜᴜᴍʙɴᴀɪʟ ᴜʀʟ ᴜsᴇ ᴛʜɪs ʙᴏᴛ - @FileToUrlX_Bot 
➤ sᴇɴᴅ ɪᴍᴀɢᴇ ɪɴ ʙᴏᴛ
➤ Reply `/telegraph`</b>"""
