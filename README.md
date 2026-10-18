# ⚡ 𝗧𝗘𝗫𝗧-𝗟𝗘𝗘𝗖𝗛 & 𝗖𝗟𝗔𝗦𝗦𝗣𝗟𝗨𝗦 𝗗𝗥𝗠 𝗕𝗢𝗧 ⚡

A high-performance Telegram Video Leech & DRM Decryption Bot built with **Pyrogram**, **yt-dlp**, and **pywidevine**. Supports batch downloading from `.txt` files and direct single-video downloading using Classplus Token & `contentHashId`.

---

## 🌟 Key Features

- 📁 **Batch File Leeching (`/upload`)**: Upload a `.txt` file containing hundreds of video/PDF links and download them sequentially.
- ⚡ **Classplus & DRM Engine (`/cp`)**: Direct single-video download by simply providing `x-access-token` and `contentHashId` or Classplus URL.
- 🔐 **Widevine DRM Decryption**: Built-in support for extracting PSSH and Widevine decryption keys (`--key kid:key`) using `.wvd` device profiles.
- 🚀 **High Speed**: Accelerated multi-connection downloads using `aria2c` and `yt-dlp`.
- 📊 **Real-Time Progress Bar**: Displays live download and upload speed, percentage, ETA, and processed size.
- 🎯 **Multi-Platform Support**:
  - Classplus (`cpvod.testbook.com`, `media-cdn.classplusapp.com`, `tencdn.classplusapp.com`, Akamai L1/L2)
  - Physics Wallah (`d1d34p8vz63oiq`, `sec1.pw.live`)
  - VisionIAS (`playlist.m3u8`)
  - CloudFront HLS & Master MPD
  - Google Drive & YouTube
  - Direct MP4 & PDF links

---

## 🤖 Bot Commands

| Command | Description |
| :--- | :--- |
| `/start` | Start the bot and view available options. |
| `/help` | Detailed guide with examples for all platforms. |
| `/dl` or `/download` | Direct single-link download (or just paste link directly in chat). |
| `/upload` | Start batch download from a `.txt` file (or just send .txt file). |
| `/cp` or `/classplus` | Direct Classplus video download with Token & `contentHashId` / URL. |
| `/stop` | Restart the bot process. |

---

## 🔑 Environment Variables

Configure these variables before running the bot:

| Variable | Required | Description | Example |
| :--- | :---: | :--- | :--- |
| `API_ID` | **Yes** | Your Telegram API ID from [my.telegram.org](https://my.telegram.org) | `29719806` |
| `API_HASH` | **Yes** | Your Telegram API Hash from [my.telegram.org](https://my.telegram.org) | `c8e87805739aa77bd5bd...` |
| `BOT_TOKEN` | **Yes** | Bot token obtained from [@BotFather](https://t.me/BotFather) | `7123456789:AAF...` |
| `PORT` | No | Port for the built-in keep-alive web server (Default: `8870` or `8080`) | `8080` |
| `WEBHOOK` | No | Keep `True` to enable dummy HTTP server for cloud platforms (Render/Railway) | `True` |

> [!TIP]
> You can set these in your hosting dashboard under **Environment Variables**, or in `modules/vars.py` directly for local testing.

---

## 🚀 Deployment Guides

---

### 1. 🟣 Deploy on Render.com (Recommended - Free Web Service)

Render allows you to run Dockerized applications with automatic builds:

1. **Fork or Push** this repository to your GitHub account.
2. Sign in to [Render.com](https://render.com).
3. Click **New +** and select **Web Service**.
4. Connect your GitHub repository.
5. In the configuration settings:
   - **Name**: `text-leech-bot` (or any name)
   - **Region**: Choose the closest region (e.g. Singapore or Frankfurt)
   - **Environment**: **`Docker`** (Render will automatically detect the `Dockerfile`)
   - **Plan**: **Free**
6. Scroll down to **Environment Variables** and add:
   - `API_ID` = `Your_Telegram_Api_ID`
   - `API_HASH` = `Your_Telegram_Api_Hash`
   - `BOT_TOKEN` = `Your_Telegram_Bot_Token`
   - `PORT` = `8080`
   - `WEBHOOK` = `True`
7. Click **Create Web Service**.
8. Once built and deployed, your bot will be live 24/7!

---

### 2. 🔴 Deploy on Heroku

Heroku supports both native Python buildpack and Docker deployment:

#### Method A: Using Heroku CLI & Docker (Recommended)
```bash
# Login to Heroku Container Registry
heroku login
heroku container:login

# Create a new Heroku app
heroku create your-bot-app-name

# Set Config Vars
heroku config:set API_ID="your_api_id" -a your-bot-app-name
heroku config:set API_HASH="your_api_hash" -a your-bot-app-name
heroku config:set BOT_TOKEN="your_bot_token" -a your-bot-app-name
heroku config:set WEBHOOK="True" -a your-bot-app-name

# Push and release Docker container
heroku container:push worker -a your-bot-app-name
heroku container:release worker -a your-bot-app-name

# Scale worker dyno
heroku ps:scale worker=1 -a your-bot-app-name
```

#### Method B: Using Buildpacks with Git
1. Add standard Python buildpack: `heroku/python`
2. Add FFmpeg buildpack: `https://github.com/jonathanong/heroku-buildpack-ffmpeg-latest.git`
3. Push to `heroku main`: `git push heroku main`
4. Scale worker: `heroku ps:scale worker=1`

---

### 3. 🚂 Deploy on Railway.app

Railway provides ultra-fast Docker deployment:

1. Sign in to [Railway.app](https://railway.app).
2. Click **+ New Project** -> **Deploy from GitHub repo**.
3. Select your repository.
4. Go to the **Variables** tab and add:
   - `API_ID` : `Your_API_ID`
   - `API_HASH` : `Your_API_HASH`
   - `BOT_TOKEN` : `Your_BOT_TOKEN`
   - `PORT` : `8080`
   - `WEBHOOK` : `True`
5. Railway automatically builds using the provided `Dockerfile`.
6. Once deployed, check the deployment logs to confirm bot startup.

---

### 4. 💻 Deploy on Localhost (Windows / Linux / macOS)

#### Prerequisites:
- Python 3.9, 3.10, or 3.11 installed
- `ffmpeg` and `aria2` installed and added to your system PATH

#### Setup Steps:

1. **Clone or navigate to the project directory**:
   ```bash
   cd Mtprs-main
   ```

2. **Create and activate a virtual environment**:
   - **Windows**:
     ```powershell
     python -m venv venv
     .\venv\Scripts\activate
     ```
   - **Linux / macOS**:
     ```bash
     python3 -m venv venv
     source venv/bin/activate
     ```

3. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

4. **Configure your credentials**:
   Edit `modules/vars.py` and put your `API_ID`, `API_HASH`, and `BOT_TOKEN`:
   ```python
   API_ID    = "12345678"
   API_HASH  = "abcdef0123456789abcdef0123456789"
   BOT_TOKEN = "1234567890:ABCdefGhIJKlmNoPQRsTUVwxyZ"
   ```

5. **Start the Bot**:
   ```bash
   python modules/main.py
   ```

---

### 5. 🟡 Deploy on Google Colab

You can run the bot for free on Google Colab using the included notebook:

1. Go to [Google Colab](https://colab.research.google.com/).
2. Click **File** -> **Upload Notebook** and upload `text_leech_bot` (or rename to `text_leech_bot.ipynb`).
3. Fill in the form fields:
   - `GITHUB_URL`: Your repository URL
   - `API_ID`: Your Telegram API ID
   - `API_HASH`: Your Telegram API Hash
   - `BOT_TOKEN`: Your Telegram Bot Token
   - `install_ffmpeg`: `Yes`
4. Click **Runtime** -> **Run all** (or press `Ctrl+F9`).
5. Colab will clone the repository, install dependencies, configure FFmpeg, and launch the bot!

---

## 📖 How to Use the Classplus (`/cp`) Feature

### Direct Download:
1. Send `/cp` in Telegram bot.
2. When prompted:
   - Enter your **Classplus Working Token** (`x-access-token`). *(Send `no` if the content is free/unrestricted)*.
   - Enter the **Classplus URL or contentHashId** (e.g. `60b8d12345` or full URL like `https://media-cdn.classplusapp.com/drm/?contentHashId=60b8d12345`).
   - Enter the **Video / Batch Name**.
   - Choose desired **Quality** (`144`, `240`, `360`, `480`, `720`, `1080`).
   - Enter caption/watermark or send `Robin` for default.
   - Send thumbnail image URL or `no`.
3. The bot automatically resolves the stream, extracts Widevine DRM keys if needed, downloads the video, and uploads it directly to your Telegram chat.

### Batch Download via `.txt` File (`/upload`):
1. Send `/upload`.
2. Upload your `.txt` file with lines formatted as:
   ```text
   Lecture 01: https://media-cdn.classplusapp.com/drm/?contentHashId=60b8d12345
   Lecture 02: https://cpvod.testbook.com/?contentHashIdl=60b8d67890
   Lecture 03: 60b8d99999
   ```
3. Follow the bot's step-by-step prompts. The bot will download and upload every video one by one.

---

## 🛠️ Troubleshooting & FAQs

- **Q: How to get Classplus `x-access-token`?**
  - Open Classplus web portal in Chrome/Firefox.
  - Press `F12` to open Developer Tools -> Go to **Network** tab.
  - Click on any course or video and look for requests to `api.classplusapp.com`.
  - In the Request Headers, copy the value of `x-access-token`.

- **Q: Download fails with 403 Forbidden on Classplus links?**
  - Make sure your `x-access-token` is valid and active.
  - The bot automatically includes required Classplus origin and referer headers (`https://web.classplusapp.com/`).

- **Q: Bot stops on free hosting platforms after inactivity?**
  - The bot includes a built-in HTTP server listening on `PORT`. On platforms like Render or Railway, use an external monitor like [UptimeRobot](https://uptimerobot.com) to ping the URL every 5 minutes to prevent sleep.

---

## 📄 License
This project is for educational and personal backup purposes only. Please follow all terms of service of the respective platforms.
