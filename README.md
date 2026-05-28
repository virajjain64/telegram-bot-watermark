# 🎬 GHOST WATERMARK X

> Production-grade Telegram watermark bot with 15 animation modes,
> FFmpeg video processing, async worker pool, and cinematic UI.

---

## ⚡ Quick Start

```bash
# 1. Clone repository
git clone https://github.com/yourrepo/ghost-watermark-x
cd ghost-watermark-x

# 2. Run automated setup
chmod +x setup.sh
./setup.sh

# 3. Edit credentials
nano .env

# 4. Start bot
source venv/bin/activate
python watermarkmain.py
```

---

## 🎭 Watermark Modes

| Mode | Description |
|------|-------------|
| `bouncing` | DVD-logo style bounce 🏓 |
| `floating` | Sine wave float motion 🌊 |
| `rotating` | Continuous rotation 🔄 |
| `scrolling` | News ticker right-to-left ⬅️ |
| `animated_moving` | Linear sweep motion ➡️ |
| `diagonal` | Diagonal movement ↗️ |
| `fullscreen` | Large sweeping overlay 🖥️ |
| `dynamic_opacity` | Pulsing transparency 👁️ |
| `tiled` | Repeating grid pattern 🔲 |
| `corner` | Fixed corner placement 📍 |
| `cinematic` | Letterbox bars 🎞️ |
| `multi_layer` | Multiple simultaneous layers 📚 |
| `transparent` | Ghost watermark effect 👻 |
| `static_text` | Fixed position text 📝 |
| `static_image` | Image overlay 🖼️ |

---

## 📋 Commands

```
/start              - Welcome message
/help               - Full command help
/ping               - Check latency
/stats              - Bot statistics
/watermark [text]   - Set watermark text
/mode [mode]        - Set animation mode
/opacity [0.0-1.0]  - Set transparency
/speed [1-10]       - Set motion speed
/font [size]        - Set font size
/position [pos]     - Set corner position
/rotate [speed]     - Set rotation speed
/queue              - Queue status
/workers            - Worker pool info
```

---

## 🚀 Deployment

### Local
```bash
python watermarkmain.py
```

### Docker
```bash
docker-compose up -d
docker-compose logs -f
```

### Railway
```bash
railway up
```

### Systemd (VPS)
```bash
sudo systemctl enable ghost_watermark_x
sudo systemctl start ghost_watermark_x
sudo journalctl -u ghost_watermark_x -f
```

---

## ⚙️ Configuration

| Variable | Default | Description |
|----------|---------|-------------|
| `API_ID` | required | Telegram API ID |
| `API_HASH` | required | Telegram API Hash |
| `BOT_TOKEN` | required | Bot token from @BotFather |
| `WORKER_COUNT` | 3 | Parallel processing workers |
| `MAX_FILE_SIZE_MB` | 2000 | Maximum file size |
| `USE_GPU` | false | NVIDIA GPU encoding |
| `LOG_LEVEL` | INFO | Logging verbosity |

---

## 📦 Supported Formats

**Video:** MP4, MKV, MOV, AVI, WEBM  
**Image:** JPG, JPEG, PNG, WebP, BMP

---

## 🛡️ Features

- ✅ Fully async architecture
- ✅ Worker pool with configurable concurrency
- ✅ FloodWait auto-handling
- ✅ Exponential backoff retries
- ✅ Automatic temp file cleanup
- ✅ Per-user configuration persistence
- ✅ Real-time progress updates
- ✅ GPU detection and hardware encoding
- ✅ Rich terminal dashboard
- ✅ Docker + Railway ready
- ✅ Systemd service support
- ✅ 24/7 stable operation

---

## 📄 License

MIT License — Free to use and modify.