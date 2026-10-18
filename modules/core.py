import os
import re
import glob
import shutil
import time
import datetime
import aiohttp
import aiofiles
import asyncio
import logging
import requests
import tgcrypto
import subprocess
import concurrent.futures

from utils import progress_bar

from pyrogram import Client, filters
from pyrogram.types import Message



def duration(filename):
    if not os.path.isfile(filename):
        return 0.0
    result = subprocess.run(["ffprobe", "-v", "error", "-show_entries",
                             "format=duration", "-of",
                             "default=noprint_wrappers=1:nokey=1", filename],
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT)
    try:
        return float(result.stdout.strip())
    except Exception:
        return 0.0
    
def exec(cmd):
        process = subprocess.run(cmd, stdout=subprocess.PIPE,stderr=subprocess.PIPE)
        output = process.stdout.decode()
        print(output)
        return output
        #err = process.stdout.decode()
def pull_run(work, cmds):
    with concurrent.futures.ThreadPoolExecutor(max_workers=work) as executor:
        print("Waiting for tasks to complete")
        fut = executor.map(exec,cmds)
async def aio(url,name):
    k = f'{name}.pdf'
    async with aiohttp.ClientSession() as session:
        async with session.get(url) as resp:
            if resp.status == 200:
                f = await aiofiles.open(k, mode='wb')
                await f.write(await resp.read())
                await f.close()
    return k


async def download(url,name):
    ka = f'{name}.pdf'
    async with aiohttp.ClientSession() as session:
        async with session.get(url) as resp:
            if resp.status == 200:
                f = await aiofiles.open(ka, mode='wb')
                await f.write(await resp.read())
                await f.close()
    return ka



def parse_vid_info(info):
    info = info.strip()
    info = info.split("\n")
    new_info = []
    temp = []
    for i in info:
        i = str(i)
        if "[" not in i and '---' not in i:
            while "  " in i:
                i = i.replace("  ", " ")
            i.strip()
            i = i.split("|")[0].split(" ",2)
            try:
                if "RESOLUTION" not in i[2] and i[2] not in temp and "audio" not in i[2]:
                    temp.append(i[2])
                    new_info.append((i[0], i[2]))
            except:
                pass
    return new_info


def vid_info(info):
    info = info.strip()
    info = info.split("\n")
    new_info = dict()
    temp = []
    for i in info:
        i = str(i)
        if "[" not in i and '---' not in i:
            while "  " in i:
                i = i.replace("  ", " ")
            i.strip()
            i = i.split("|")[0].split(" ",3)
            try:
                if "RESOLUTION" not in i[2] and i[2] not in temp and "audio" not in i[2]:
                    temp.append(i[2])
                    
                    # temp.update(f'{i[2]}')
                    # new_info.append((i[2], i[0]))
                    #  mp4,mkv etc ==== f"({i[1]})" 
                    
                    new_info.update({f'{i[2]}':f'{i[0]}'})

            except:
                pass
    return new_info



async def run(cmd):
    proc = await asyncio.create_subprocess_shell(
        cmd,
        stdout=asyncio.subprocess.PIPE,
        stderr=asyncio.subprocess.PIPE)

    stdout, stderr = await proc.communicate()

    print(f'[{cmd!r} exited with {proc.returncode}]')
    if proc.returncode == 1:
        return False
    if stdout:
        return f'[stdout]\n{stdout.decode()}'
    if stderr:
        return f'[stderr]\n{stderr.decode()}'

    

def old_download(url, file_name, chunk_size = 1024 * 10):
    if os.path.exists(file_name):
        os.remove(file_name)
    r = requests.get(url, allow_redirects=True, stream=True)
    with open(file_name, 'wb') as fd:
        for chunk in r.iter_content(chunk_size=chunk_size):
            if chunk:
                fd.write(chunk)
    return file_name


def human_readable_size(size, decimal_places=2):
    for unit in ['B', 'KB', 'MB', 'GB', 'TB', 'PB']:
        if size < 1024.0 or unit == 'PB':
            break
        size /= 1024.0
    return f"{size:.{decimal_places}f} {unit}"


def time_name():
    date = datetime.date.today()
    now = datetime.datetime.now()
    current_time = now.strftime("%H%M%S")
    return f"{date} {current_time}.mp4"


def get_n_m3u8dl_bin():
    """Finds N_m3u8DL-RE binary on Windows, Linux, and Docker, or auto-downloads if missing."""
    candidates = [
        "/usr/local/bin/N_m3u8DL-RE",
        "/usr/bin/N_m3u8DL-RE",
        os.path.join(os.getcwd(), "bin", "N_m3u8DL-RE"),
        os.path.join(os.getcwd(), "bin", "N_m3u8DL-RE.exe"),
        os.path.join(os.getcwd(), "N_m3u8DL-RE"),
        os.path.join(os.getcwd(), "N_m3u8DL-RE.exe"),
        os.path.join(os.path.dirname(__file__), "..", "bin", "N_m3u8DL-RE"),
        os.path.join(os.path.dirname(__file__), "..", "N_m3u8DL-RE"),
        os.path.join(os.path.dirname(__file__), "..", "N_m3u8DL-RE.exe"),
    ]
    for c in candidates:
        if os.path.isfile(c):
            if os.name != 'nt':
                try:
                    os.chmod(c, 0o755)
                except Exception:
                    pass
            return os.path.abspath(c)
    w = shutil.which("N_m3u8DL-RE") or shutil.which("N_m3u8DL-RE.exe")
    if w:
        return w

    # Fallback: Auto-download if not installed anywhere
    bin_dir = os.path.join(os.getcwd(), "bin")
    os.makedirs(bin_dir, exist_ok=True)

    if os.name != 'nt':
        target = os.path.join(bin_dir, "N_m3u8DL-RE")
        if not os.path.isfile(target):
            try:
                import urllib.request
                import tarfile
                print("[Auto-Installer] N_m3u8DL-RE not found on Linux. Downloading Linux x64 binary...")
                url = "https://github.com/nilaoda/N_m3u8DL-RE/releases/download/v0.6.0-beta/N_m3u8DL-RE_v0.6.0-beta_linux-x64_20260629.tar.gz"
                tmp_tar = os.path.join(bin_dir, "n_m3u8.tar.gz")
                urllib.request.urlretrieve(url, tmp_tar)
                with tarfile.open(tmp_tar, "r:gz") as tar:
                    tar.extractall(path=bin_dir)
                if os.path.exists(tmp_tar):
                    os.remove(tmp_tar)
                print(f"[Auto-Installer] Successfully installed N_m3u8DL-RE at {target}")
            except Exception as e:
                print(f"[Auto-Installer] Failed to download N_m3u8DL-RE: {e}")
        if os.path.isfile(target):
            try:
                os.chmod(target, 0o755)
            except Exception:
                pass
            return os.path.abspath(target)
        return "N_m3u8DL-RE"
    else:
        target = os.path.join(bin_dir, "N_m3u8DL-RE.exe")
        if not os.path.isfile(target):
            try:
                import urllib.request
                import zipfile
                print("[Auto-Installer] N_m3u8DL-RE.exe not found on Windows. Downloading Win x64 binary...")
                url = "https://github.com/nilaoda/N_m3u8DL-RE/releases/download/v0.6.0-beta/N_m3u8DL-RE_v0.6.0-beta_win-x64_20260629.zip"
                tmp_zip = os.path.join(bin_dir, "n_m3u8.zip")
                urllib.request.urlretrieve(url, tmp_zip)
                with zipfile.ZipFile(tmp_zip, 'r') as zip_ref:
                    zip_ref.extractall(bin_dir)
                if os.path.exists(tmp_zip):
                    os.remove(tmp_zip)
                print(f"[Auto-Installer] Successfully installed N_m3u8DL-RE.exe at {target}")
            except Exception as e:
                print(f"[Auto-Installer] Failed to download N_m3u8DL-RE.exe: {e}")
        if os.path.isfile(target):
            return os.path.abspath(target)
        return "N_m3u8DL-RE.exe"


async def download_drm_mpd(url: str, name: str, keys: list = None, quality: str = "720"):
    """
    Downloads and decrypts MPD / M3U8 stream using N_m3u8DL-RE with FFmpeg merging.
    """
    n_bin = get_n_m3u8dl_bin()
    clean_name = re.sub(r'[\\/*?:"<>|]', '', name).strip()
    
    # Remove existing files with the same name before downloading
    for ext in [".mp4", ".mkv", ".ts"]:
        f_old = f"{clean_name}{ext}"
        if os.path.isfile(f_old):
            try:
                os.remove(f_old)
            except Exception:
                pass

    cmd_args = [
        n_bin,
        url,
        "--auto-select",
        "--save-dir", ".",
        "--save-name", clean_name,
        "-M", "format=mp4",
        "--del-after-done",
        "--thread-count", "16",
        "--download-retry-count", "5",
        "--check-segments-count", "false",
    ]

    # Selective quality with fallback so it never fails due to missing resolution
    if quality:
        digits = re.findall(r'\d+', str(quality))
        if digits:
            q_val = digits[0]
            cmd_args.extend(["-sv", f'res="{q_val}*|.*":for=best', "-sa", "for=best"])
        else:
            cmd_args.extend(["-sv", "for=best", "-sa", "for=best"])
    else:
        cmd_args.extend(["-sv", "for=best", "-sa", "for=best"])

    # Headers for ClassPlus / Testbook / CDN
    if any(x in url.lower() for x in ["classplus", "media-cdn", "testbook"]):
        cmd_args.extend([
            "-H", "Referer: https://web.classplusapp.com/",
            "-H", "Origin: https://web.classplusapp.com",
            "-H", "User-Agent: Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36"
        ])
    else:
        cmd_args.extend([
            "-H", "User-Agent: Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36"
        ])

    # If mp4decrypt or ffmpeg exists, pass it
    mp4dec = shutil.which("mp4decrypt") or ("mp4decrypt.exe" if os.path.isfile("mp4decrypt.exe") else None)
    if mp4dec:
        cmd_args.extend(["--decryption-binary-path", os.path.abspath(mp4dec)])

    ffm = shutil.which("ffmpeg") or ("ffmpeg.exe" if os.path.isfile("ffmpeg.exe") else None)
    if ffm:
        cmd_args.extend(["--ffmpeg-binary-path", os.path.abspath(ffm)])

    if keys:
        for k in keys:
            if k and isinstance(k, str) and k.strip():
                cmd_args.extend(["--key", k.strip()])

    print(f"[N_m3u8DL-RE Download] Executing: {' '.join(cmd_args)}")
    logging.info(f"[N_m3u8DL-RE Download] Executing: {' '.join(cmd_args)}")

    proc = await asyncio.create_subprocess_exec(
        *cmd_args,
        stdout=asyncio.subprocess.PIPE,
        stderr=asyncio.subprocess.STDOUT
    )
    stdout, _ = await proc.communicate()
    output_str = stdout.decode(errors='ignore') if stdout else ""
    print(f"[N_m3u8DL-RE Output Tail]:\n{output_str[-800:]}")

    # Check for expected file
    for ext in [".mp4", ".mkv", ".ts"]:
        f = f"{clean_name}{ext}"
        if os.path.isfile(f) and os.path.getsize(f) > 1000:
            return f

    escaped_name = glob.escape(clean_name)
    matches = glob.glob(f"{escaped_name}*.mp4") or glob.glob(f"{escaped_name}*.mkv")
    for m in matches:
        if os.path.isfile(m) and os.path.getsize(m) > 1000 and not m.endswith(".jpg"):
            return m

    raise Exception(f"N_m3u8DL-RE download failed or output file not found.\n{output_str[-400:]}")


async def download_video(url, cmd, name):
    download_cmd = f'{cmd} -R 25 --fragment-retries 25 --external-downloader aria2c --downloader-args "aria2c: -x 16 -j 32"'
    global failed_counter
    print(download_cmd)
    logging.info(download_cmd)
    k = subprocess.run(download_cmd, shell=True)
    if "visionias" in cmd and k.returncode != 0 and failed_counter <= 10:
        failed_counter += 1
        await asyncio.sleep(5)
        await download_video(url, cmd, name)
    failed_counter = 0

    clean_name = name.replace('"', '').replace("'", "").strip()
    for ext in ["", ".mp4", ".mkv", ".webm", ".mp4.webm"]:
        cand = f"{clean_name}{ext}" if not clean_name.endswith(ext) or not ext else clean_name
        if os.path.isfile(cand) and os.path.getsize(cand) > 1000:
            return cand

    name_no_ext = os.path.splitext(clean_name)[0]
    for ext in [".mp4", ".mkv", ".webm", ".mp4.webm"]:
        cand = f"{name_no_ext}{ext}"
        if os.path.isfile(cand) and os.path.getsize(cand) > 1000:
            return cand

    matches = glob.glob(f"{name_no_ext}*")
    for m in matches:
        if os.path.isfile(m) and os.path.getsize(m) > 1000 and not m.endswith(".jpg"):
            return m

    raise Exception(f"Video download failed or output file not found for: {name}")


async def send_doc(bot: Client, m: Message, cc, ka, cc1, prog, count, name):
    reply = await m.reply_text(f"Uploading » `{name}`")
    time.sleep(1)
    start_time = time.time()
    await m.reply_document(ka, caption=cc1)
    count += 1
    await reply.delete(True)
    time.sleep(1)
    os.remove(ka)
    time.sleep(3)


async def send_vid(bot: Client, m: Message, cc, filename, thumb, name, prog):
    if not os.path.isfile(filename):
        raise Exception(f"Video file to upload does not exist: {filename}")
    subprocess.run(f'ffmpeg -i "{filename}" -ss 00:01:00 -vframes 1 "{filename}.jpg"', shell=True)
    try:
        await prog.delete(True)
    except Exception:
        pass
    reply = await m.reply_text(f"**⥣ Uploading ...** » `{name}`")
    try:
        if thumb == "no" or not os.path.isfile(thumb):
            thumbnail = f"{filename}.jpg" if os.path.isfile(f"{filename}.jpg") else None
        else:
            thumbnail = thumb
    except Exception as e:
        thumbnail = None

    dur = int(duration(filename))
    start_time = time.time()

    try:
        await m.reply_video(filename, caption=cc, supports_streaming=True, height=720, width=1280, thumb=thumbnail, duration=dur, progress=progress_bar, progress_args=(reply, start_time))
    except Exception:
        await m.reply_document(filename, caption=cc, progress=progress_bar, progress_args=(reply, start_time))

    if os.path.isfile(filename):
        os.remove(filename)
    if os.path.isfile(f"{filename}.jpg"):
        os.remove(f"{filename}.jpg")
    try:
        await reply.delete(True)
    except Exception:
        pass
    
