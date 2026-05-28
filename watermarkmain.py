#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
╔══════════════════════════════════════════════════════════════════════════════╗
║                                                                              ║
║   🎬  GHOST WATERMARK X  🎬                                                  ║
║                                                                              ║
║   Production-Grade Telegram Watermark Bot                                    ║
║   Built with: Telethon | FFmpeg | Pillow | asyncio | aiofiles | rich        ║
║                                                                              ║
║   Architecture: Fully Async | Worker Pool | Queue System | Auto-Recovery    ║
║   Version: 2.0.0                                                             ║
║   Python: 3.11+                                                              ║
║                                                                              ║
╚══════════════════════════════════════════════════════════════════════════════╝
"""

# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# STANDARD LIBRARY IMPORTS
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
import asyncio
import json
import logging
import math
import os
import random
import re
import shutil
import signal
import subprocess
import sys
import tempfile
import time
import traceback
import uuid
from collections import defaultdict
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from enum import Enum, auto
from functools import wraps
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional, Tuple, Union

# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# THIRD-PARTY IMPORTS
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
try:
    import aiofiles
    import aiofiles.os
    from dotenv import load_dotenv
    from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
    from rich import box
    from rich.columns import Columns
    from rich.console import Console
    from rich.layout import Layout
    from rich.live import Live
    from rich.logging import RichHandler
    from rich.panel import Panel
    from rich.progress import (
        BarColumn,
        DownloadColumn,
        MofNCompleteColumn,
        Progress,
        SpinnerColumn,
        TaskID,
        TextColumn,
        TimeElapsedColumn,
        TimeRemainingColumn,
        TransferSpeedColumn,
    )
    from rich.table import Table
    from rich.text import Text
    from rich.theme import Theme
    from telethon import TelegramClient, events, functions, types
    from telethon.errors import (
        FloodWaitError,
        FilePartMissingError,
        NetworkMigrateError,
        PhoneMigrateError,
        ServerError,
        SessionPasswordNeededError,
    )
    from telethon.tl.types import (
        DocumentAttributeVideo,
        DocumentAttributeFilename,
        InputMediaUploadedDocument,
        MessageMediaDocument,
        MessageMediaPhoto,
    )
except ImportError as e:
    print(f"[FATAL] Missing dependency: {e}")
    print("Run: pip install -r requirements.txt")
    sys.exit(1)

# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# LOAD ENVIRONMENT VARIABLES
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
load_dotenv()

# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# RICH CONSOLE SETUP - Custom Ghost Theme
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
GHOST_THEME = Theme(
    {
        "info": "cyan bold",
        "warning": "yellow bold",
        "error": "red bold",
        "success": "green bold",
        "processing": "magenta bold",
        "header": "bold bright_white on dark_blue",
        "stat": "bright_cyan",
        "queue": "bright_yellow",
        "worker": "bright_green",
        "ffmpeg": "bright_magenta",
        "upload": "bright_blue",
        "download": "bright_cyan",
        "ghost": "bold bright_white",
    }
)

console = Console(theme=GHOST_THEME, markup=True)

# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# LOGGING SETUP
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
def setup_logging(level: str = "INFO") -> logging.Logger:
    """Configure rich-powered logging for the entire application."""
    logging.basicConfig(
        level=getattr(logging, level.upper(), logging.INFO),
        format="%(message)s",
        datefmt="[%X]",
        handlers=[
            RichHandler(
                console=console,
                rich_tracebacks=True,
                tracebacks_show_locals=True,
                show_time=True,
                show_level=True,
                show_path=False,
                markup=True,
            )
        ],
    )
    # Silence noisy loggers
    logging.getLogger("telethon").setLevel(logging.WARNING)
    logging.getLogger("PIL").setLevel(logging.WARNING)
    return logging.getLogger("GhostWatermarkX")


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# ENUMERATIONS - Watermark Types and Modes
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
class WatermarkMode(str, Enum):
    """All supported watermark animation/positioning modes."""
    STATIC_TEXT       = "static_text"
    STATIC_IMAGE      = "static_image"
    TRANSPARENT       = "transparent"
    ANIMATED_MOVING   = "animated_moving"
    FLOATING          = "floating"
    BOUNCING          = "bouncing"
    ROTATING          = "rotating"
    CORNER            = "corner"
    FULLSCREEN        = "fullscreen"
    DYNAMIC_OPACITY   = "dynamic_opacity"
    SCROLLING         = "scrolling"
    TILED             = "tiled"
    DIAGONAL          = "diagonal"
    CINEMATIC         = "cinematic"
    MULTI_LAYER       = "multi_layer"


class CornerPosition(str, Enum):
    """Corner positions for static watermarks."""
    TOP_LEFT      = "top_left"
    TOP_RIGHT     = "top_right"
    BOTTOM_LEFT   = "bottom_left"
    BOTTOM_RIGHT  = "bottom_right"
    CENTER        = "center"


class MediaType(str, Enum):
    """Supported media types for processing."""
    VIDEO   = "video"
    PHOTO   = "photo"
    DOCUMENT= "document"


class JobStatus(str, Enum):
    """Processing job lifecycle states."""
    QUEUED      = "queued"
    DOWNLOADING = "downloading"
    PROCESSING  = "processing"
    UPLOADING   = "uploading"
    DONE        = "done"
    FAILED      = "failed"
    CANCELLED   = "cancelled"


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# DATACLASSES - Typed Configuration Structures
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
@dataclass
class WatermarkConfig:
    """
    Complete watermark configuration for a processing job.
    Every parameter is fully typed and documented.
    """
    # Core settings
    text: str                       = "🎬 GHOST WATERMARK X"
    image_path: Optional[str]       = None
    mode: WatermarkMode             = WatermarkMode.BOUNCING

    # Visual settings
    font_size: int                  = 36
    font_path: Optional[str]        = None
    color: str                      = "white"
    opacity: float                  = 0.6           # 0.0 - 1.0
    shadow: bool                    = True
    shadow_color: str               = "black"
    shadow_offset: int              = 2

    # Motion settings
    speed: float                    = 2.0           # pixels per frame
    angle: float                    = 0.0           # degrees
    rotation_speed: float           = 2.0           # degrees per frame
    bounce: bool                    = True

    # Position settings
    position: CornerPosition        = CornerPosition.BOTTOM_RIGHT
    margin: int                     = 20            # pixels from edge

    # Scale settings
    scale: float                    = 1.0

    # Advanced motion
    float_amplitude: float          = 30.0          # float wave amplitude
    float_frequency: float          = 0.05          # float wave frequency

    # Tiling settings
    tile_spacing_x: int             = 200
    tile_spacing_y: int             = 150
    tile_angle: float               = -45.0

    # Cinematic settings
    cinematic_bar_height: float     = 0.1           # fraction of height

    # Opacity animation
    opacity_min: float              = 0.2
    opacity_max: float              = 0.9
    opacity_speed: float            = 0.02

    # Multi-layer count
    layer_count: int                = 3


@dataclass
class BotConfig:
    """
    Master bot configuration loaded from .env and config.json.
    """
    # Telegram credentials
    api_id: int                     = 36421171
    api_hash: str                   = "069627fa19eb45a775ce87939f1768c5"
    bot_token: str                  = "8469622714:AAGnEcRmfYtEEOLJ7vfIEHJ0NBhHESPOUZ4"

    # Worker configuration
    worker_count: int               = 3
    max_queue_size: int             = 50

    # File limits
    max_file_size_mb: int           = 2000          # 2GB max
    chunk_size: int                 = 1024 * 1024   # 1MB chunks

    # Paths
    temp_dir: str                   = "/tmp/ghost_watermark"
    config_file: str                = "config.json"

    # Logging
    log_level: str                  = "INFO"

    # FFmpeg
    ffmpeg_path: str                = "ffmpeg"
    ffprobe_path: str               = "ffprobe"
    use_gpu: bool                   = False         # Auto-detected at startup

    # Timeouts (seconds)
    download_timeout: int           = 3600
    processing_timeout: int         = 7200
    upload_timeout: int             = 3600

    # Retry settings
    max_retries: int                = 3
    retry_delay: float              = 5.0

    # Progress update interval (seconds)
    progress_update_interval: float = 3.0


@dataclass
class ProcessingJob:
    """
    Represents a single media processing job in the queue.
    """
    job_id: str
    user_id: int
    chat_id: int
    message_id: int
    media_type: MediaType
    file_name: str
    file_size: int
    watermark_config: WatermarkConfig
    status: JobStatus               = JobStatus.QUEUED
    created_at: float               = field(default_factory=time.time)
    started_at: Optional[float]     = None
    completed_at: Optional[float]   = None
    progress: float                 = 0.0
    stage: str                      = "Queued"
    error: Optional[str]            = None
    input_path: Optional[str]       = None
    output_path: Optional[str]      = None
    progress_message_id: Optional[int] = None


@dataclass
class BotStats:
    """Live statistics tracker for the bot dashboard."""
    total_jobs: int                 = 0
    completed_jobs: int             = 0
    failed_jobs: int                = 0
    active_jobs: int                = 0
    total_bytes_processed: int      = 0
    uptime_start: float             = field(default_factory=time.time)
    queue_size: int                 = 0

    @property
    def uptime(self) -> str:
        """Human-readable uptime string."""
        delta = timedelta(seconds=int(time.time() - self.uptime_start))
        total = int(delta.total_seconds())
        h = total // 3600
        m = (total % 3600) // 60
        s = total % 60
        return f"{h:02d}:{m:02d}:{s:02d}"

    @property
    def success_rate(self) -> float:
        """Job success rate as percentage."""
        if self.total_jobs == 0:
            return 100.0
        return (self.completed_jobs / self.total_jobs) * 100


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# DECORATORS - Retry and Error Handling
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
def async_retry(
    max_retries: int = 3,
    delay: float = 5.0,
    exceptions: Tuple = (Exception,),
    backoff: float = 2.0,
):
    """
    Async retry decorator with exponential backoff.
    
    Args:
        max_retries: Maximum number of retry attempts
        delay: Initial delay between retries (seconds)
        exceptions: Tuple of exception types to catch and retry
        backoff: Multiplier applied to delay after each retry
    """
    def decorator(func: Callable) -> Callable:
        @wraps(func)
        async def wrapper(*args, **kwargs):
            last_exception = None
            current_delay = delay
            for attempt in range(max_retries + 1):
                try:
                    return await func(*args, **kwargs)
                except FloodWaitError as e:
                    # Special handling for Telegram flood wait
                    wait_time = e.seconds + 5
                    logger.warning(
                        f"[yellow]FloodWait: Sleeping {wait_time}s "
                        f"(attempt {attempt + 1}/{max_retries + 1})[/yellow]"
                    )
                    await asyncio.sleep(wait_time)
                    last_exception = e
                except exceptions as e:
                    last_exception = e
                    if attempt < max_retries:
                        logger.warning(
                            f"[yellow]Retry {attempt + 1}/{max_retries} "
                            f"after {current_delay:.1f}s: {e}[/yellow]"
                        )
                        await asyncio.sleep(current_delay)
                        current_delay *= backoff
                    else:
                        logger.error(
                            f"[error]All {max_retries} retries exhausted: {e}[/error]"
                        )
            raise last_exception
        return wrapper
    return decorator


def log_execution(func: Callable) -> Callable:
    """Decorator that logs function entry/exit and timing."""
    @wraps(func)
    async def wrapper(*args, **kwargs):
        start = time.perf_counter()
        logger.debug(f"[cyan]→ {func.__name__}[/cyan]")
        try:
            result = await func(*args, **kwargs)
            elapsed = time.perf_counter() - start
            logger.debug(f"[green]✓ {func.__name__} ({elapsed:.2f}s)[/green]")
            return result
        except Exception as e:
            elapsed = time.perf_counter() - start
            logger.error(f"[error]✗ {func.__name__} ({elapsed:.2f}s): {e}[/error]")
            raise
    return wrapper


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# UTILITY FUNCTIONS
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
def format_bytes(size: int) -> str:
    """Format bytes into human-readable string."""
    for unit in ["B", "KB", "MB", "GB", "TB"]:
        if size < 1024.0:
            return f"{size:.1f} {unit}"
        size /= 1024.0
    return f"{size:.1f} PB"


def format_speed(bps: float) -> str:
    """Format bytes per second into human-readable speed string."""
    return f"{format_bytes(int(bps))}/s"


def format_eta(seconds: float) -> str:
    """Format seconds into human-readable ETA string."""
    if seconds <= 0 or seconds == float("inf"):
        return "∞"
    if seconds < 60:
        return f"{int(seconds)}s"
    if seconds < 3600:
        return f"{int(seconds // 60)}m {int(seconds % 60)}s"
    h = int(seconds // 3600)
    m = int((seconds % 3600) // 60)
    return f"{h}h {m}m"


def create_progress_bar(
    progress: float,
    width: int = 20,
    filled_char: str = "█",
    empty_char: str = "░",
) -> str:
    """Create an animated unicode progress bar."""
    filled = int(progress * width)
    empty = width - filled
    bar = filled_char * filled + empty_char * empty
    return f"[{bar}]"


def sanitize_filename(name: str) -> str:
    """Remove unsafe characters from filenames."""
    name = re.sub(r'[<>:"/\\|?*\x00-\x1f]', "_", name)
    name = name.strip(". ")
    return name[:200] if name else "output"


async def ensure_dir(path: str) -> None:
    """Ensure a directory exists, creating it if necessary."""
    await aiofiles.os.makedirs(path, exist_ok=True)


async def safe_delete(path: Optional[str]) -> None:
    """Safely delete a file without raising exceptions."""
    if path and os.path.exists(path):
        try:
            await aiofiles.os.remove(path)
            logger.debug(f"[dim]Deleted: {path}[/dim]")
        except Exception as e:
            logger.warning(f"[yellow]Could not delete {path}: {e}[/yellow]")


def hex_to_rgb(color: str) -> Tuple[int, int, int]:
    """Convert hex color string to RGB tuple."""
    color = color.lstrip("#")
    if len(color) == 3:
        color = "".join(c * 2 for c in color)
    return tuple(int(color[i : i + 2], 16) for i in (0, 2, 4))


def color_to_ffmpeg(color: str) -> str:
    """Convert color name or hex to FFmpeg color format."""
    color_map = {
        "white": "white",
        "black": "black",
        "red": "red",
        "blue": "blue",
        "green": "green",
        "yellow": "yellow",
        "cyan": "cyan",
        "magenta": "magenta",
        "orange": "orange",
        "pink": "pink",
        "purple": "purple",
    }
    return color_map.get(color.lower(), color)


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# CONFIG MANAGER - Persistent User Settings
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
class ConfigManager:
    """
    Manages persistent per-user watermark configurations.
    Stores settings in JSON file for durability across restarts.
    """

    def __init__(self, config_file: str):
        self.config_file = Path(config_file)
        self._data: Dict[str, Any] = {}
        self._lock = asyncio.Lock()

    async def load(self) -> None:
        """Load configuration from JSON file."""
        if self.config_file.exists():
            try:
                async with aiofiles.open(self.config_file, "r") as f:
                    content = await f.read()
                    self._data = json.loads(content)
                logger.info(
                    f"[success]Config loaded: {len(self._data)} users[/success]"
                )
            except Exception as e:
                logger.warning(f"[yellow]Config load failed: {e}, starting fresh[/yellow]")
                self._data = {}
        else:
            self._data = {}
            logger.info("[info]No config file found, using defaults[/info]")

    async def save(self) -> None:
        """Persist configuration to JSON file."""
        async with self._lock:
            try:
                async with aiofiles.open(self.config_file, "w") as f:
                    await f.write(json.dumps(self._data, indent=2))
            except Exception as e:
                logger.error(f"[error]Config save failed: {e}[/error]")

    def get_user_config(self, user_id: int) -> WatermarkConfig:
        """Retrieve watermark configuration for a specific user."""
        user_data = self._data.get(str(user_id), {})
        config = WatermarkConfig()
        # Apply stored settings over defaults
        for key, value in user_data.items():
            if hasattr(config, key):
                try:
                    attr_type = type(getattr(config, key))
                    if isinstance(getattr(config, key), Enum):
                        # Handle enum fields
                        enum_class = type(getattr(config, key))
                        setattr(config, key, enum_class(value))
                    else:
                        setattr(config, key, attr_type(value))
                except Exception:
                    pass  # Use default if conversion fails
        return config

    async def update_user_config(
        self, user_id: int, **kwargs: Any
    ) -> WatermarkConfig:
        """Update specific fields in a user's watermark configuration."""
        uid = str(user_id)
        if uid not in self._data:
            self._data[uid] = {}

        for key, value in kwargs.items():
            if isinstance(value, Enum):
                self._data[uid][key] = value.value
            else:
                self._data[uid][key] = value

        await self.save()
        return self.get_user_config(user_id)

    async def reset_user_config(self, user_id: int) -> WatermarkConfig:
        """Reset a user's configuration to defaults."""
        uid = str(user_id)
        if uid in self._data:
            del self._data[uid]
            await self.save()
        return WatermarkConfig()


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# FFMPEG ENGINE - Core Video Processing
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
class FFmpegEngine:
    """
    Professional FFmpeg wrapper with full watermark filter generation.
    Supports all 15 watermark modes with advanced filter graph construction.
    """

    def __init__(self, bot_config: BotConfig):
        self.config = bot_config
        self.gpu_available = False
        self._check_ffmpeg()
        self._detect_gpu()

    def _check_ffmpeg(self) -> None:
        """Verify FFmpeg is installed and accessible."""
        try:
            result = subprocess.run(
                [self.config.ffmpeg_path, "-version"],
                capture_output=True,
                text=True,
                timeout=10,
            )
            if result.returncode != 0:
                raise RuntimeError("FFmpeg returned non-zero exit code")
            version_line = result.stdout.split("\n")[0]
            logger.info(f"[success]FFmpeg found: {version_line}[/success]")
        except FileNotFoundError:
            logger.error("[error]FFmpeg not found! Install FFmpeg first.[/error]")
            sys.exit(1)
        except Exception as e:
            logger.error(f"[error]FFmpeg check failed: {e}[/error]")
            sys.exit(1)

    def _detect_gpu(self) -> None:
        """Detect NVIDIA GPU for hardware-accelerated encoding."""
        try:
            result = subprocess.run(
                [self.config.ffmpeg_path, "-encoders"],
                capture_output=True,
                text=True,
                timeout=10,
            )
            if "h264_nvenc" in result.stdout:
                self.gpu_available = True
                logger.info("[success]NVIDIA GPU encoding detected (h264_nvenc)[/success]")
            elif "h264_videotoolbox" in result.stdout:
                self.gpu_available = True
                logger.info("[success]Apple GPU encoding detected (videotoolbox)[/success]")
            else:
                logger.info("[info]No GPU encoder found, using CPU (libx264)[/info]")
        except Exception:
            self.gpu_available = False

    async def get_video_info(self, file_path: str) -> Dict[str, Any]:
        """
        Extract comprehensive video metadata using ffprobe.
        
        Returns:
            Dictionary containing width, height, duration, fps, codec info
        """
        cmd = [
            self.config.ffprobe_path,
            "-v", "quiet",
            "-print_format", "json",
            "-show_format",
            "-show_streams",
            file_path,
        ]
        try:
            proc = await asyncio.create_subprocess_exec(
                *cmd,
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE,
            )
            stdout, stderr = await asyncio.wait_for(
                proc.communicate(), timeout=60
            )
            info = json.loads(stdout.decode())

            # Extract video stream info
            video_stream = next(
                (s for s in info.get("streams", [])
                 if s.get("codec_type") == "video"),
                {},
            )
            audio_stream = next(
                (s for s in info.get("streams", [])
                 if s.get("codec_type") == "audio"),
                None,
            )
            format_info = info.get("format", {})

            # Parse frame rate (can be fraction like "30000/1001")
            fps_str = video_stream.get("r_frame_rate", "30/1")
            try:
                num, den = fps_str.split("/")
                fps = float(num) / float(den)
            except Exception:
                fps = 30.0

            return {
                "width": int(video_stream.get("width", 1920)),
                "height": int(video_stream.get("height", 1080)),
                "duration": float(format_info.get("duration", 0)),
                "fps": fps,
                "video_codec": video_stream.get("codec_name", "h264"),
                "audio_codec": audio_stream.get("codec_name") if audio_stream else None,
                "has_audio": audio_stream is not None,
                "bit_rate": int(format_info.get("bit_rate", 0)),
                "size": int(format_info.get("size", 0)),
                "pix_fmt": video_stream.get("pix_fmt", "yuv420p"),
            }
        except Exception as e:
            logger.error(f"[error]ffprobe failed: {e}[/error]")
            # Return safe defaults
            return {
                "width": 1920, "height": 1080, "duration": 0,
                "fps": 30.0, "video_codec": "h264",
                "audio_codec": "aac", "has_audio": True,
                "bit_rate": 4000000, "size": 0, "pix_fmt": "yuv420p",
            }

    def _build_filter_complex(
        self,
        wm_config: WatermarkConfig,
        video_info: Dict[str, Any],
    ) -> Tuple[str, List[str]]:
        """
        Build the complete FFmpeg filter complex string based on watermark mode.
        
        Returns:
            Tuple of (filter_string, extra_input_files)
        """
        W = video_info["width"]
        H = video_info["height"]
        fps = video_info["fps"]
        duration = video_info["duration"]
        extra_inputs = []

        # FFmpeg color format
        fc = color_to_ffmpeg(wm_config.color)
        alpha_val = int(wm_config.opacity * 255)

        # Font selection
        font_arg = ""
        if wm_config.font_path and os.path.exists(wm_config.font_path):
            font_arg = f":fontfile={wm_config.font_path}"

        # ── Helper: safe drawtext escape ──────────────────────────────────────
        def esc(text: str) -> str:
            """Escape special characters for FFmpeg drawtext."""
            return (
                text.replace("\\", "\\\\")
                    .replace("'", "\\'")
                    .replace(":", "\\:")
                    .replace("%", "\\%")
            )

        text_esc = esc(wm_config.text)
        fs = wm_config.font_size
        spd = wm_config.speed
        margin = wm_config.margin

        # ── Shadow drawing helper ─────────────────────────────────────────────
        def shadow_filter(x_expr: str, y_expr: str) -> str:
            if wm_config.shadow:
                sx = f"({x_expr})+{wm_config.shadow_offset}"
                sy = f"({y_expr})+{wm_config.shadow_offset}"
                return (
                    f"drawtext=text='{text_esc}'{font_arg}"
                    f":fontsize={fs}:fontcolor={wm_config.shadow_color}@0.5"
                    f":x={sx}:y={sy}"
                )
            return ""

        # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
        # MODE: STATIC TEXT
        # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
        if wm_config.mode == WatermarkMode.STATIC_TEXT:
            # Fixed position based on corner setting
            x, y = self._corner_to_xy(wm_config.position, W, H, fs, margin)
            shadow = shadow_filter(str(x), str(y))
            main = (
                f"drawtext=text='{text_esc}'{font_arg}"
                f":fontsize={fs}:fontcolor={fc}@{wm_config.opacity}"
                f":x={x}:y={y}"
            )
            filt = f"{shadow},{main}" if shadow else main
            return filt, extra_inputs

        # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
        # MODE: TRANSPARENT
        # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
        elif wm_config.mode == WatermarkMode.TRANSPARENT:
            x, y = self._corner_to_xy(wm_config.position, W, H, fs, margin)
            opacity = min(0.4, wm_config.opacity)
            main = (
                f"drawtext=text='{text_esc}'{font_arg}"
                f":fontsize={fs}:fontcolor={fc}@{opacity}"
                f":x={x}:y={y}"
            )
            return main, extra_inputs

        # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
        # MODE: BOUNCING (DVD Logo style)
        # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
        elif wm_config.mode == WatermarkMode.BOUNCING:
            # DVD-logo bounce using FFmpeg's modulo arithmetic
            # Period in frames for full bounce cycle
            tw = fs * len(wm_config.text) * 0.6   # Approximate text width
            th = fs * 1.2                           # Approximate text height
            pw = max(1, W - tw)
            ph = max(1, H - th)
            period_x = max(1, int(pw / spd))
            period_y = max(1, int(ph / spd))

            x_expr = (
                f"abs(mod(t*{spd*fps:.0f}/1,{2*pw:.0f})-{pw:.0f})"
            )
            y_expr = (
                f"abs(mod(t*{spd*fps*0.7:.0f}/1,{2*ph:.0f})-{ph:.0f})"
            )
            shadow = shadow_filter(x_expr, y_expr)
            main = (
                f"drawtext=text='{text_esc}'{font_arg}"
                f":fontsize={fs}:fontcolor={fc}@{wm_config.opacity}"
                f":x={x_expr}:y={y_expr}"
            )
            filt = f"{shadow},{main}" if shadow else main
            return filt, extra_inputs

        # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
        # MODE: ANIMATED MOVING (Linear left-to-right scroll)
        # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
        elif wm_config.mode == WatermarkMode.ANIMATED_MOVING:
            y = H // 2 - fs // 2
            x_expr = f"mod(t*{spd * 50:.1f}, {W + 200:.0f}) - 200"
            shadow = shadow_filter(x_expr, str(y))
            main = (
                f"drawtext=text='{text_esc}'{font_arg}"
                f":fontsize={fs}:fontcolor={fc}@{wm_config.opacity}"
                f":x={x_expr}:y={y}"
            )
            filt = f"{shadow},{main}" if shadow else main
            return filt, extra_inputs

        # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
        # MODE: FLOATING (Sine wave motion)
        # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
        elif wm_config.mode == WatermarkMode.FLOATING:
            cx = W // 2
            cy = H // 2
            amp = wm_config.float_amplitude
            freq = wm_config.float_frequency
            x_expr = f"{cx} + {amp:.0f}*sin(2*PI*{freq:.4f}*t)"
            y_expr = f"{cy} + {amp:.0f}*cos(2*PI*{freq:.4f}*1.3*t)"
            shadow = shadow_filter(x_expr, y_expr)
            main = (
                f"drawtext=text='{text_esc}'{font_arg}"
                f":fontsize={fs}:fontcolor={fc}@{wm_config.opacity}"
                f":x={x_expr}:y={y_expr}"
            )
            filt = f"{shadow},{main}" if shadow else main
            return filt, extra_inputs

        # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
        # MODE: ROTATING (Text angle changes over time)
        # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
        elif wm_config.mode == WatermarkMode.ROTATING:
            cx = W // 2
            cy = H // 2
            rot_speed = wm_config.rotation_speed
            x_expr = f"{cx}"
            y_expr = f"{cy}"
            angle_expr = f"t*{rot_speed:.2f}*PI/180"
            main = (
                f"drawtext=text='{text_esc}'{font_arg}"
                f":fontsize={fs}:fontcolor={fc}@{wm_config.opacity}"
                f":x={x_expr}:y={y_expr}"
                f":angle={angle_expr}"
            )
            return main, extra_inputs

        # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
        # MODE: CORNER (Fixed corner position)
        # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
        elif wm_config.mode == WatermarkMode.CORNER:
            x, y = self._corner_to_xy(wm_config.position, W, H, fs, margin)
            shadow = shadow_filter(str(x), str(y))
            main = (
                f"drawtext=text='{text_esc}'{font_arg}"
                f":fontsize={fs}:fontcolor={fc}@{wm_config.opacity}"
                f":x={x}:y={y}"
                f":box=1:boxcolor=black@0.3:boxborderw=5"
            )
            filt = f"{shadow},{main}" if shadow else main
            return filt, extra_inputs

        # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
        # MODE: FULLSCREEN MOVING (Large text sweeping full screen)
        # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
        elif wm_config.mode == WatermarkMode.FULLSCREEN:
            large_fs = max(fs * 2, H // 8)
            x_expr = f"mod(t*{spd * 30:.1f}, {W * 2:.0f}) - {W:.0f}"
            y_expr = f"mod(t*{spd * 20:.1f}, {H:.0f})"
            main = (
                f"drawtext=text='{text_esc}'{font_arg}"
                f":fontsize={large_fs}:fontcolor={fc}@{wm_config.opacity * 0.5}"
                f":x={x_expr}:y={y_expr}"
            )
            return main, extra_inputs

        # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
        # MODE: DYNAMIC OPACITY (Pulsing transparency)
        # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
        elif wm_config.mode == WatermarkMode.DYNAMIC_OPACITY:
            x, y = self._corner_to_xy(wm_config.position, W, H, fs, margin)
            op_min = wm_config.opacity_min
            op_max = wm_config.opacity_max
            op_spd = wm_config.opacity_speed
            op_range = op_max - op_min
            # Sine wave for smooth opacity oscillation
            alpha_expr = f"{op_min:.2f}+{op_range:.2f}*abs(sin(2*PI*{op_spd:.4f}*t))"
            main = (
                f"drawtext=text='{text_esc}'{font_arg}"
                f":fontsize={fs}:fontcolor={fc}@{alpha_expr}"
                f":x={x}:y={y}"
            )
            return main, extra_inputs

        # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
        # MODE: SCROLLING (Right-to-left news ticker)
        # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
        elif wm_config.mode == WatermarkMode.SCROLLING:
            y = H - fs * 2 - margin
            # Scroll from right to left
            x_expr = f"{W:.0f} - mod(t*{spd * 80:.1f}, {W + 600:.0f})"
            shadow = shadow_filter(x_expr, str(y))
            bg_bar = (
                f"drawbox=x=0:y={y - 10}:w={W}:h={fs + 20}"
                f":color=black@0.5:t=fill"
            )
            main = (
                f"drawtext=text='{text_esc}'{font_arg}"
                f":fontsize={fs}:fontcolor={fc}@{wm_config.opacity}"
                f":x={x_expr}:y={y}"
            )
            parts = [bg_bar]
            if shadow:
                parts.append(shadow)
            parts.append(main)
            return ",".join(parts), extra_inputs

        # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
        # MODE: TILED (Repeating watermarks across the frame)
        # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
        elif wm_config.mode == WatermarkMode.TILED:
            sx = wm_config.tile_spacing_x
            sy = wm_config.tile_spacing_y
            tile_angle = wm_config.tile_angle
            parts = []
            # Generate grid of watermarks
            cols = (W // sx) + 2
            rows = (H // sy) + 2
            for row in range(rows):
                for col in range(cols):
                    tx = col * sx - (sx // 2 if row % 2 else 0)
                    ty = row * sy
                    parts.append(
                        f"drawtext=text='{text_esc}'{font_arg}"
                        f":fontsize={fs // 2}:fontcolor={fc}@{wm_config.opacity * 0.5}"
                        f":x={tx}:y={ty}:angle={math.radians(tile_angle):.4f}"
                    )
            return ",".join(parts[:20]), extra_inputs  # Limit to 20 tiles for performance

        # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
        # MODE: DIAGONAL (Watermark moves diagonally)
        # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
        elif wm_config.mode == WatermarkMode.DIAGONAL:
            x_expr = f"mod(t*{spd * 40:.1f}, {W + 200:.0f}) - 100"
            y_expr = f"mod(t*{spd * 25:.1f}, {H + 100:.0f}) - 50"
            angle_rad = math.radians(wm_config.angle if wm_config.angle else 45)
            shadow = shadow_filter(x_expr, y_expr)
            main = (
                f"drawtext=text='{text_esc}'{font_arg}"
                f":fontsize={fs}:fontcolor={fc}@{wm_config.opacity}"
                f":x={x_expr}:y={y_expr}"
                f":angle={angle_rad:.4f}"
            )
            filt = f"{shadow},{main}" if shadow else main
            return filt, extra_inputs

        # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
        # MODE: CINEMATIC (Letterbox bars with centered text)
        # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
        elif wm_config.mode == WatermarkMode.CINEMATIC:
            bar_h = int(H * wm_config.cinematic_bar_height)
            top_bar = (
                f"drawbox=x=0:y=0:w={W}:h={bar_h}"
                f":color=black@0.85:t=fill"
            )
            bottom_bar = (
                f"drawbox=x=0:y={H - bar_h}:w={W}:h={bar_h}"
                f":color=black@0.85:t=fill"
            )
            cx = W // 2
            text_y = H - bar_h + (bar_h - fs) // 2
            main = (
                f"drawtext=text='{text_esc}'{font_arg}"
                f":fontsize={fs}:fontcolor={fc}@{wm_config.opacity}"
                f":x=(w-text_w)/2:y={text_y}"
            )
            return f"{top_bar},{bottom_bar},{main}", extra_inputs

        # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
        # MODE: MULTI-LAYER (Multiple watermarks at different positions)
        # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
        elif wm_config.mode == WatermarkMode.MULTI_LAYER:
            layers = []
            positions = [
                CornerPosition.TOP_LEFT,
                CornerPosition.TOP_RIGHT,
                CornerPosition.BOTTOM_LEFT,
                CornerPosition.BOTTOM_RIGHT,
                CornerPosition.CENTER,
            ]
            count = min(wm_config.layer_count, len(positions))
            for i in range(count):
                x, y = self._corner_to_xy(positions[i], W, H, fs, margin)
                # Each layer has slightly different opacity and offset
                opacity_layer = wm_config.opacity * (0.6 + i * 0.1)
                opacity_layer = min(opacity_layer, 1.0)
                layers.append(
                    f"drawtext=text='{text_esc}'{font_arg}"
                    f":fontsize={fs - i * 4}:fontcolor={fc}@{opacity_layer}"
                    f":x={x}:y={y}"
                )
            return ",".join(layers), extra_inputs

        # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
        # MODE: STATIC IMAGE (PIL-based, fallback to corner text)
        # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
        elif wm_config.mode == WatermarkMode.STATIC_IMAGE:
            # Image watermark is handled separately via PIL pre-processing
            # For FFmpeg, fall back to corner text
            x, y = self._corner_to_xy(wm_config.position, W, H, fs, margin)
            main = (
                f"drawtext=text='{text_esc}'{font_arg}"
                f":fontsize={fs}:fontcolor={fc}@{wm_config.opacity}"
                f":x={x}:y={y}"
            )
            return main, extra_inputs

        # Default fallback
        x, y = self._corner_to_xy(wm_config.position, W, H, fs, margin)
        main = (
            f"drawtext=text='{text_esc}'{font_arg}"
            f":fontsize={fs}:fontcolor={fc}@{wm_config.opacity}"
            f":x={x}:y={y}"
        )
        return main, extra_inputs

    def _corner_to_xy(
        self,
        position: CornerPosition,
        W: int, H: int,
        fs: int,
        margin: int,
    ) -> Tuple[str, str]:
        """Convert corner position enum to FFmpeg x/y coordinate expressions."""
        tw_approx = fs * 0.6  # approx char width
        if position == CornerPosition.TOP_LEFT:
            return str(margin), str(margin)
        elif position == CornerPosition.TOP_RIGHT:
            return f"w-text_w-{margin}", str(margin)
        elif position == CornerPosition.BOTTOM_LEFT:
            return str(margin), f"h-text_h-{margin}"
        elif position == CornerPosition.BOTTOM_RIGHT:
            return f"w-text_w-{margin}", f"h-text_h-{margin}"
        else:  # CENTER
            return "(w-text_w)/2", "(h-text_h)/2"

    def _build_encode_args(
        self,
        video_info: Dict[str, Any],
        output_path: str,
    ) -> List[str]:
        """
        Build optimal FFmpeg encoding arguments.
        Selects GPU or CPU encoder and appropriate quality settings.
        """
        args = []

        if self.gpu_available and self.config.use_gpu:
            # NVIDIA hardware encoding
            args += ["-c:v", "h264_nvenc", "-preset", "slow", "-cq", "23"]
        else:
            # CPU libx264 with quality-focused settings
            args += ["-c:v", "libx264", "-preset", "medium", "-crf", "23"]

        args += [
            "-c:a", "aac" if video_info.get("has_audio") else "none",
            "-b:a", "192k",
            "-movflags", "+faststart",
            "-pix_fmt", "yuv420p",
            output_path,
        ]
        return args

    async def apply_watermark(
        self,
        input_path: str,
        output_path: str,
        wm_config: WatermarkConfig,
        progress_callback: Optional[Callable] = None,
    ) -> bool:
        """
        Main watermark application entry point.
        
        Builds complete FFmpeg command, executes it, and streams
        progress updates via callback.
        
        Args:
            input_path: Path to source video/image
            output_path: Path for watermarked output
            wm_config: Watermark configuration
            progress_callback: Async function called with (progress_float, stage_str)
        
        Returns:
            True on success, False on failure
        """
        video_info = await self.get_video_info(input_path)
        filter_str, extra_inputs = self._build_filter_complex(wm_config, video_info)
        encode_args = self._build_encode_args(video_info, output_path)

        # Build complete FFmpeg command
        cmd = [self.config.ffmpeg_path, "-y"]

        # Add any extra input files (for image overlays)
        for ei in extra_inputs:
            cmd += ["-i", ei]

        cmd += [
            "-i", input_path,
            "-vf", filter_str,
        ]

        # Preserve audio if present
        if not video_info.get("has_audio"):
            cmd += ["-an"]

        cmd += encode_args

        logger.info(f"[ffmpeg]FFmpeg command: {' '.join(cmd[:8])}...[/ffmpeg]")

        # Execute FFmpeg with real-time progress parsing
        try:
            proc = await asyncio.create_subprocess_exec(
                *cmd,
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE,
            )

            duration = video_info.get("duration", 1.0)
            total_frames = max(1, duration * video_info.get("fps", 30))

            # Real-time stderr parsing for progress
            stderr_output = []
            async for line in proc.stderr:
                decoded = line.decode("utf-8", errors="replace").strip()
                stderr_output.append(decoded)

                # Parse time= from FFmpeg output for progress
                if "time=" in decoded and progress_callback:
                    try:
                        time_str = re.search(r"time=(\d+):(\d+):(\d+\.\d+)", decoded)
                        if time_str:
                            h, m, s = (
                                int(time_str.group(1)),
                                int(time_str.group(2)),
                                float(time_str.group(3)),
                            )
                            current_time = h * 3600 + m * 60 + s
                            prog = min(current_time / max(duration, 1), 0.99)
                            await progress_callback(prog, "🎬 Processing Video")
                    except Exception:
                        pass

            await proc.wait()

            if proc.returncode != 0:
                error_output = "\n".join(stderr_output[-20:])
                logger.error(f"[error]FFmpeg failed (code {proc.returncode}):\n{error_output}[/error]")
                return False

            if progress_callback:
                await progress_callback(1.0, "✅ Processing Complete")

            logger.info("[success]FFmpeg processing completed successfully[/success]")
            return True

        except asyncio.TimeoutError:
            logger.error("[error]FFmpeg process timed out[/error]")
            try:
                proc.kill()
            except Exception:
                pass
            return False
        except Exception as e:
            logger.error(f"[error]FFmpeg execution error: {e}[/error]")
            return False

    async def apply_image_watermark(
        self,
        input_path: str,
        output_path: str,
        wm_config: WatermarkConfig,
    ) -> bool:
        """
        Apply watermark to a static image using Pillow.
        
        Handles all image formats and applies the configured watermark
        text or image overlay with proper transparency.
        """
        try:
            # Open source image
            img = Image.open(input_path).convert("RGBA")
            W, H = img.size

            # Create transparent overlay
            overlay = Image.new("RGBA", img.size, (0, 0, 0, 0))
            draw = ImageDraw.Draw(overlay)

            # Load font
            try:
                if wm_config.font_path and os.path.exists(wm_config.font_path):
                    font = ImageFont.truetype(wm_config.font_path, wm_config.font_size)
                else:
                    font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", wm_config.font_size)
            except Exception:
                try:
                    font = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", wm_config.font_size)
                except Exception:
                    font = ImageFont.load_default()

            # Get text dimensions
            bbox = draw.textbbox((0, 0), wm_config.text, font=font)
            tw = bbox[2] - bbox[0]
            th = bbox[3] - bbox[1]

            # Calculate position
            margin = wm_config.margin
            pos_map = {
                CornerPosition.TOP_LEFT: (margin, margin),
                CornerPosition.TOP_RIGHT: (W - tw - margin, margin),
                CornerPosition.BOTTOM_LEFT: (margin, H - th - margin),
                CornerPosition.BOTTOM_RIGHT: (W - tw - margin, H - th - margin),
                CornerPosition.CENTER: ((W - tw) // 2, (H - th) // 2),
            }
            x, y = pos_map.get(wm_config.position, (margin, margin))

            # Convert color
            try:
                alpha = int(wm_config.opacity * 255)
                if wm_config.color.startswith("#"):
                    r, g, b = hex_to_rgb(wm_config.color)
                    color = (r, g, b, alpha)
                else:
                    color_map = {
                        "white": (255, 255, 255, alpha),
                        "black": (0, 0, 0, alpha),
                        "red": (255, 0, 0, alpha),
                        "blue": (0, 0, 255, alpha),
                        "green": (0, 255, 0, alpha),
                        "yellow": (255, 255, 0, alpha),
                    }
                    color = color_map.get(wm_config.color.lower(), (255, 255, 255, alpha))
            except Exception:
                color = (255, 255, 255, int(wm_config.opacity * 255))

            # Draw shadow if enabled
            if wm_config.shadow:
                shadow_alpha = int(wm_config.opacity * 255 * 0.5)
                shadow_color = (0, 0, 0, shadow_alpha)
                draw.text(
                    (x + wm_config.shadow_offset, y + wm_config.shadow_offset),
                    wm_config.text,
                    font=font,
                    fill=shadow_color,
                )

            # Draw main watermark text
            draw.text((x, y), wm_config.text, font=font, fill=color)

            # Composite overlay onto image
            composited = Image.alpha_composite(img, overlay)

            # Save as RGB (remove alpha for JPEG compatibility)
            if output_path.lower().endswith((".jpg", ".jpeg")):
                composited = composited.convert("RGB")
                composited.save(output_path, "JPEG", quality=95)
            else:
                composited.save(output_path, "PNG", optimize=True)

            return True

        except Exception as e:
            logger.error(f"[error]PIL watermark failed: {e}[/error]")
            return False


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# PROGRESS TRACKER - Live Telegram Message Updates
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
class ProgressTracker:
    """
    Manages cinematic progress updates sent to Telegram.
    Uses throttling to avoid FloodWait errors.
    """

    # Unicode block characters for progress bar
    PROGRESS_CHARS = ["▏", "▎", "▍", "▌", "▋", "▊", "▉", "█"]
    SPINNER_FRAMES = ["⠋", "⠙", "⠹", "⠸", "⠼", "⠴", "⠦", "⠧", "⠇", "⠏"]

    def __init__(
        self,
        client: TelegramClient,
        chat_id: int,
        message_id: int,
        update_interval: float = 3.0,
    ):
        self.client = client
        self.chat_id = chat_id
        self.message_id = message_id
        self.update_interval = update_interval
        self.last_update = 0.0
        self.spinner_idx = 0
        self._start_time = time.time()
        self._bytes_start = 0
        self._current_bytes = 0
        self._total_bytes = 0

    def _build_progress_bar(self, progress: float, width: int = 20) -> str:
        """Build a smooth unicode progress bar with sub-character precision."""
        filled_blocks = progress * width
        full_blocks = int(filled_blocks)
        partial = filled_blocks - full_blocks
        empty_blocks = width - full_blocks - (1 if partial > 0 else 0)

        bar = "█" * full_blocks
        if partial > 0 and len(bar) < width:
            # Pick the right partial block character
            idx = int(partial * len(self.PROGRESS_CHARS))
            idx = min(idx, len(self.PROGRESS_CHARS) - 1)
            bar += self.PROGRESS_CHARS[idx]
        bar += "░" * max(0, empty_blocks)

        return f"[{bar}]"

    def _spinner(self) -> str:
        """Get next spinner frame."""
        frame = self.SPINNER_FRAMES[self.spinner_idx % len(self.SPINNER_FRAMES)]
        self.spinner_idx += 1
        return frame

    def build_progress_message(
        self,
        job: "ProcessingJob",
        progress: float,
        stage: str,
        speed_bps: float = 0,
        eta_seconds: float = 0,
    ) -> str:
        """
        Build the full cinematic progress message string.
        
        Creates a beautifully formatted Telegram message with:
        - Status header
        - Animated progress bar
        - Speed and ETA
        - Processing stage
        """
        spinner = self._spinner()
        bar = self._build_progress_bar(progress)
        pct = f"{progress * 100:.1f}%"
        elapsed = time.time() - self._start_time
        elapsed_str = format_eta(elapsed)

        # Speed and ETA display
        speed_str = format_speed(speed_bps) if speed_bps > 0 else "—"
        eta_str = format_eta(eta_seconds) if eta_seconds > 0 else "—"

        # File size info
        file_size_str = format_bytes(job.file_size)

        msg = (
            f"🎬 **GHOST WATERMARK X**\n"
            f"━━━━━━━━━━━━━━━━━━━━━━\n"
            f"\n"
            f"📄 **File:** `{job.file_name[:40]}`\n"
            f"📦 **Size:** `{file_size_str}`\n"
            f"🎭 **Mode:** `{job.watermark_config.mode.value}`\n"
            f"\n"
            f"{spinner} **{stage}**\n"
            f"\n"
            f"`{bar}` **{pct}**\n"
            f"\n"
            f"⚡ **Speed:** `{speed_str}`\n"
            f"⏱️ **Elapsed:** `{elapsed_str}`\n"
            f"⏳ **ETA:** `{eta_str}`\n"
            f"\n"
            f"━━━━━━━━━━━━━━━━━━━━━━\n"
            f"🆔 Job: `{job.job_id[:8]}`"
        )
        return msg

    async def update(
        self,
        job: "ProcessingJob",
        progress: float,
        stage: str,
        speed_bps: float = 0,
        eta_seconds: float = 0,
        force: bool = False,
    ) -> None:
        """
        Send or edit progress message in Telegram.
        
        Throttles updates to respect Telegram rate limits.
        Force=True bypasses throttling (used for completion/error).
        """
        now = time.time()
        if not force and (now - self.last_update) < self.update_interval:
            return

        self.last_update = now
        try:
            msg = self.build_progress_message(
                job, progress, stage, speed_bps, eta_seconds
            )
            await self.client.edit_message(
                self.chat_id, self.message_id, msg, parse_mode="md"
            )
        except FloodWaitError as e:
            await asyncio.sleep(e.seconds)
        except Exception as e:
            logger.debug(f"[dim]Progress update failed: {e}[/dim]")


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# WORKER POOL - Async Job Processing
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
class WorkerPool:
    """
    Manages a pool of async workers that process jobs from a shared queue.
    
    Features:
    - Configurable worker count
    - Graceful shutdown
    - Job state tracking
    - Per-job cancellation
    """

    def __init__(
        self,
        worker_count: int,
        process_func: Callable,
        max_queue_size: int = 50,
    ):
        self.worker_count = worker_count
        self.process_func = process_func
        self.queue: asyncio.Queue = asyncio.Queue(maxsize=max_queue_size)
        self.active_jobs: Dict[str, ProcessingJob] = {}
        self._workers: List[asyncio.Task] = []
        self._lock = asyncio.Lock()
        self._running = False

    async def start(self) -> None:
        """Start all worker coroutines."""
        self._running = True
        self._workers = [
            asyncio.create_task(
                self._worker_loop(i),
                name=f"worker-{i}",
            )
            for i in range(self.worker_count)
        ]
        logger.info(
            f"[worker]Worker pool started: {self.worker_count} workers[/worker]"
        )

    async def stop(self) -> None:
        """Gracefully stop all workers."""
        self._running = False
        # Send sentinel values to unblock workers
        for _ in range(self.worker_count):
            await self.queue.put(None)
        # Wait for all workers to finish
        if self._workers:
            await asyncio.gather(*self._workers, return_exceptions=True)
        logger.info("[worker]Worker pool stopped[/worker]")

    async def submit(self, job: ProcessingJob) -> bool:
        """
        Submit a job to the processing queue.
        
        Returns:
            True if queued successfully, False if queue is full
        """
        try:
            self.queue.put_nowait(job)
            async with self._lock:
                self.active_jobs[job.job_id] = job
            logger.info(
                f"[queue]Job queued: {job.job_id[:8]} "
                f"(queue size: {self.queue.qsize()})[/queue]"
            )
            return True
        except asyncio.QueueFull:
            logger.warning("[warning]Queue is full, rejecting job[/warning]")
            return False

    async def _worker_loop(self, worker_id: int) -> None:
        """
        Main worker loop - continuously pulls and processes jobs.
        
        Each worker independently processes jobs from the shared queue,
        allowing multiple files to be processed concurrently.
        """
        logger.info(f"[worker]Worker {worker_id} started[/worker]")
        while self._running:
            try:
                job = await asyncio.wait_for(
                    self.queue.get(), timeout=1.0
                )
            except asyncio.TimeoutError:
                continue
            except Exception:
                continue

            if job is None:
                break  # Sentinel received

            logger.info(
                f"[worker]Worker {worker_id} processing job {job.job_id[:8]}[/worker]"
            )
            try:
                await asyncio.wait_for(
                    self.process_func(job),
                    timeout=7200,  # 2-hour hard timeout
                )
            except asyncio.TimeoutError:
                logger.error(
                    f"[error]Job {job.job_id[:8]} timed out after 2 hours[/error]"
                )
                job.status = JobStatus.FAILED
                job.error = "Processing timed out"
            except Exception as e:
                logger.error(
                    f"[error]Worker {worker_id} job error: {e}\n"
                    f"{traceback.format_exc()}[/error]"
                )
                job.status = JobStatus.FAILED
                job.error = str(e)
            finally:
                self.queue.task_done()
                async with self._lock:
                    self.active_jobs.pop(job.job_id, None)

        logger.info(f"[worker]Worker {worker_id} stopped[/worker]")

    @property
    def queue_size(self) -> int:
        """Current number of jobs waiting in queue."""
        return self.queue.qsize()

    @property
    def active_count(self) -> int:
        """Number of jobs currently being processed."""
        return len(self.active_jobs)


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# MEDIA PROCESSOR - Download, Watermark, Upload Pipeline
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
class MediaProcessor:
    """
    Complete media processing pipeline.
    
    Handles the full lifecycle:
    1. Download from Telegram
    2. Detect media type
    3. Apply watermark (FFmpeg for video, PIL for images)
    4. Upload processed result
    5. Cleanup temp files
    """

    def __init__(
        self,
        client: TelegramClient,
        bot_config: BotConfig,
        ffmpeg_engine: FFmpegEngine,
        stats: BotStats,
    ):
        self.client = client
        self.config = bot_config
        self.ffmpeg = ffmpeg_engine
        self.stats = stats

    @async_retry(max_retries=3, delay=5.0, exceptions=(Exception,))
    async def download_file(
        self,
        message: types.Message,
        output_dir: str,
        progress_callback: Optional[Callable] = None,
    ) -> Optional[str]:
        """
        Download media from a Telegram message with progress tracking.
        
        Handles large files efficiently using Telethon's built-in
        chunked download with real-time progress callbacks.
        
        Returns:
            Local path to downloaded file, or None on failure
        """
        # Determine output filename
        file_name = "media_file"
        file_ext = ".bin"

        if hasattr(message, "document") and message.document:
            doc = message.document
            # Check for filename attribute
            for attr in doc.attributes:
                if isinstance(attr, DocumentAttributeFilename):
                    file_name = sanitize_filename(
                        Path(attr.file_name).stem
                    )
                    file_ext = Path(attr.file_name).suffix or ".bin"
                    break
                elif isinstance(attr, DocumentAttributeVideo):
                    file_name = f"video_{int(time.time())}"
                    file_ext = ".mp4"
        elif hasattr(message, "photo") and message.photo:
            file_name = f"photo_{int(time.time())}"
            file_ext = ".jpg"

        output_path = os.path.join(output_dir, f"{file_name}{file_ext}")

        logger.info(f"[download]Downloading: {file_name}{file_ext}[/download]")

        start_time = time.time()
        downloaded_bytes = [0]

        def _dl_progress(current: int, total: int) -> None:
            """Internal download progress handler."""
            downloaded_bytes[0] = current
            if progress_callback and total > 0:
                elapsed = time.time() - start_time
                speed = current / max(elapsed, 0.1)
                eta = (total - current) / max(speed, 1)
                asyncio.get_event_loop().create_task(
                    progress_callback(current / total, "⬇️ Downloading", speed, eta)
                )

        try:
            await self.client.download_media(
                message,
                file=output_path,
                progress_callback=_dl_progress,
            )

            if not os.path.exists(output_path):
                logger.error("[error]Download completed but file not found[/error]")
                return None

            size = os.path.getsize(output_path)
            logger.info(
                f"[success]Downloaded: {format_bytes(size)} in "
                f"{time.time() - start_time:.1f}s[/success]"
            )
            return output_path

        except Exception as e:
            logger.error(f"[error]Download failed: {e}[/error]")
            return None

    async def _upload_video(
        self,
        chat_id: int,
        reply_to: int,
        file_path: str,
        file_name: str,
        video_info: Dict[str, Any],
        progress_callback: Optional[Callable] = None,
    ) -> bool:
        """
        Upload processed video to Telegram as a proper video message.
        
        Uses streaming upload with progress tracking and proper
        video attributes for Telegram to recognize it as a video.
        """
        start_time = time.time()
        file_size = os.path.getsize(file_path)
        uploaded_bytes = [0]

        def _ul_progress(current: int, total: int) -> None:
            """Internal upload progress handler."""
            uploaded_bytes[0] = current
            if progress_callback and total > 0:
                elapsed = time.time() - start_time
                speed = current / max(elapsed, 0.1)
                eta = (total - current) / max(speed, 1)
                asyncio.get_event_loop().create_task(
                    progress_callback(current / total, "⬆️ Uploading", speed, eta)
                )

        try:
            # Build video attributes
            attributes = [
                DocumentAttributeVideo(
                    duration=int(video_info.get("duration", 0)),
                    w=video_info.get("width", 1920),
                    h=video_info.get("height", 1080),
                    supports_streaming=True,
                ),
                DocumentAttributeFilename(file_name=file_name),
            ]

            # Generate thumbnail (first frame)
            thumb_path = file_path + "_thumb.jpg"
            thumb_success = await self._generate_thumbnail(
                file_path, thumb_path
            )
            thumb = open(thumb_path, "rb") if thumb_success else None

            try:
                await self.client.send_file(
                    chat_id,
                    file_path,
                    reply_to=reply_to,
                    attributes=attributes,
                    thumb=thumb,
                    caption=(
                        "🎬 **GHOST WATERMARK X**\n"
                        "✅ Watermark applied successfully!\n"
                        f"📦 Size: `{format_bytes(file_size)}`"
                    ),
                    parse_mode="md",
                    progress_callback=_ul_progress,
                    supports_streaming=True,
                )
                return True
            finally:
                if thumb:
                    thumb.close()
                await safe_delete(thumb_path)

        except Exception as e:
            logger.error(f"[error]Video upload failed: {e}[/error]")
            return False

    async def _upload_photo(
        self,
        chat_id: int,
        reply_to: int,
        file_path: str,
        progress_callback: Optional[Callable] = None,
    ) -> bool:
        """Upload processed image to Telegram."""
        try:
            file_size = os.path.getsize(file_path)
            await self.client.send_file(
                chat_id,
                file_path,
                reply_to=reply_to,
                caption=(
                    "🎬 **GHOST WATERMARK X**\n"
                    "✅ Watermark applied!\n"
                    f"📦 Size: `{format_bytes(file_size)}`"
                ),
                parse_mode="md",
            )
            return True
        except Exception as e:
            logger.error(f"[error]Photo upload failed: {e}[/error]")
            return False

    async def _generate_thumbnail(
        self, video_path: str, thumb_path: str
    ) -> bool:
        """Generate a thumbnail from the first frame of a video."""
        try:
            cmd = [
                self.config.ffmpeg_path,
                "-y", "-i", video_path,
                "-ss", "00:00:01",
                "-vframes", "1",
                "-vf", "scale=320:180:force_original_aspect_ratio=decrease",
                "-q:v", "2",
                thumb_path,
            ]
            proc = await asyncio.create_subprocess_exec(
                *cmd,
                stdout=asyncio.subprocess.DEVNULL,
                stderr=asyncio.subprocess.DEVNULL,
            )
            await asyncio.wait_for(proc.communicate(), timeout=30)
            return os.path.exists(thumb_path)
        except Exception:
            return False

    async def process_job(self, job: ProcessingJob) -> None:
        """
        Execute the full processing pipeline for a single job.
        
        This is the main job handler called by worker pool workers.
        Manages the complete lifecycle from download to upload.
        """
        job.status = JobStatus.DOWNLOADING
        job.started_at = time.time()

        # Create job-specific temp directory
        job_temp_dir = os.path.join(self.config.temp_dir, job.job_id)
        await ensure_dir(job_temp_dir)

        # Send initial progress message
        prog_msg = await self.client.send_message(
            job.chat_id,
            (
                f"🎬 **GHOST WATERMARK X**\n"
                f"━━━━━━━━━━━━━━━━━━━━━━\n"
                f"📄 **File:** `{job.file_name[:40]}`\n"
                f"⏳ Starting download...\n"
                f"🆔 Job: `{job.job_id[:8]}`"
            ),
            reply_to=job.message_id,
            parse_mode="md",
        )
        job.progress_message_id = prog_msg.id

        # Create progress tracker
        tracker = ProgressTracker(
            client=self.client,
            chat_id=job.chat_id,
            message_id=prog_msg.id,
            update_interval=self.config.progress_update_interval,
        )

        async def progress_cb(
            prog: float,
            stage: str,
            speed: float = 0,
            eta: float = 0,
        ) -> None:
            """Unified progress callback wrapper."""
            job.progress = prog
            job.stage = stage
            await tracker.update(job, prog, stage, speed, eta)

        try:
            # ── Step 1: Get the original message ─────────────────────────────
            try:
                orig_msg = await self.client.get_messages(
                    job.chat_id, ids=job.message_id
                )
            except Exception as e:
                raise RuntimeError(f"Cannot retrieve original message: {e}")

            # ── Step 2: Download media ────────────────────────────────────────
            job.status = JobStatus.DOWNLOADING
            input_path = await self.download_file(
                orig_msg, job_temp_dir, progress_cb
            )
            if not input_path:
                raise RuntimeError("Download failed after all retries")
            job.input_path = input_path

            # ── Step 3: Apply watermark ───────────────────────────────────────
            job.status = JobStatus.PROCESSING
            output_filename = f"watermarked_{Path(input_path).stem}.mp4"

            # Determine if this is an image or video
            is_image = job.media_type == MediaType.PHOTO or any(
                input_path.lower().endswith(ext)
                for ext in [".jpg", ".jpeg", ".png", ".webp", ".bmp", ".gif"]
            )

            if is_image:
                # Image processing via PIL
                out_ext = Path(input_path).suffix or ".jpg"
                output_filename = f"watermarked_{Path(input_path).stem}{out_ext}"
                output_path = os.path.join(job_temp_dir, output_filename)
                await progress_cb(0.1, "🖼️ Processing Image")
                success = await self.ffmpeg.apply_image_watermark(
                    input_path, output_path, job.watermark_config
                )
                await progress_cb(0.9, "🖼️ Image Watermarked")
            else:
                # Video processing via FFmpeg
                output_path = os.path.join(job_temp_dir, output_filename)
                success = await self.ffmpeg.apply_watermark(
                    input_path,
                    output_path,
                    job.watermark_config,
                    progress_callback=lambda p, s: progress_cb(
                        0.1 + p * 0.7, s
                    ),
                )

            if not success:
                raise RuntimeError("Watermark processing failed")
            job.output_path = output_path

            # ── Step 4: Upload result ─────────────────────────────────────────
            job.status = JobStatus.UPLOADING
            await progress_cb(0.85, "⬆️ Preparing Upload", force=True)

            if is_image:
                upload_ok = await self._upload_photo(
                    job.chat_id,
                    job.message_id,
                    output_path,
                    lambda p, s, sp=0, e=0: progress_cb(
                        0.85 + p * 0.15, s, sp, e
                    ),
                )
            else:
                video_info = await self.ffmpeg.get_video_info(output_path)
                upload_ok = await self._upload_video(
                    job.chat_id,
                    job.message_id,
                    output_path,
                    output_filename,
                    video_info,
                    lambda p, s, sp=0, e=0: progress_cb(
                        0.85 + p * 0.15, s, sp, e
                    ),
                )

            if not upload_ok:
                raise RuntimeError("Upload failed after all retries")

            # ── Step 5: Mark complete ─────────────────────────────────────────
            job.status = JobStatus.DONE
            job.completed_at = time.time()
            job.progress = 1.0

            elapsed = job.completed_at - job.started_at
            size = os.path.getsize(output_path)
            self.stats.total_bytes_processed += size

            # Update final progress message
            await self.client.edit_message(
                job.chat_id,
                prog_msg.id,
                (
                    f"✅ **GHOST WATERMARK X - Complete!**\n"
                    f"━━━━━━━━━━━━━━━━━━━━━━\n"
                    f"📄 **File:** `{job.file_name[:40]}`\n"
                    f"🎭 **Mode:** `{job.watermark_config.mode.value}`\n"
                    f"⏱️ **Time:** `{elapsed:.1f}s`\n"
                    f"📦 **Output Size:** `{format_bytes(size)}`\n"
                    f"✨ Watermark applied successfully!"
                ),
                parse_mode="md",
            )

            self.stats.completed_jobs += 1
            logger.info(
                f"[success]Job {job.job_id[:8]} completed in {elapsed:.1f}s[/success]"
            )

        except Exception as e:
            # ── Handle failure ────────────────────────────────────────────────
            job.status = JobStatus.FAILED
            job.error = str(e)
            job.completed_at = time.time()
            self.stats.failed_jobs += 1

            logger.error(
                f"[error]Job {job.job_id[:8]} failed: {e}\n"
                f"{traceback.format_exc()}[/error]"
            )

            try:
                await self.client.edit_message(
                    job.chat_id,
                    prog_msg.id,
                    (
                        f"❌ **GHOST WATERMARK X - Failed**\n"
                        f"━━━━━━━━━━━━━━━━━━━━━━\n"
                        f"📄 **File:** `{job.file_name[:40]}`\n"
                        f"💀 **Error:** `{str(e)[:200]}`\n"
                        f"🆔 Job: `{job.job_id[:8]}`\n\n"
                        f"Please try again or contact support."
                    ),
                    parse_mode="md",
                )
            except Exception:
                pass

        finally:
            # ── Cleanup temp files ────────────────────────────────────────────
            try:
                if os.path.exists(job_temp_dir):
                    shutil.rmtree(job_temp_dir, ignore_errors=True)
                    logger.debug(f"[dim]Cleaned up: {job_temp_dir}[/dim]")
            except Exception as e:
                logger.warning(f"[yellow]Cleanup failed: {e}[/yellow]")

            self.stats.active_jobs = max(0, self.stats.active_jobs - 1)


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# TERMINAL DASHBOARD - Rich Live Display
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
class TerminalDashboard:
    """
    Live terminal dashboard powered by Rich.
    
    Displays real-time bot statistics, active jobs, and queue status
    in a beautiful formatted terminal interface.
    """

    def __init__(
        self,
        stats: BotStats,
        worker_pool: "WorkerPool",
    ):
        self.stats = stats
        self.worker_pool = worker_pool
        self._task: Optional[asyncio.Task] = None

    def _build_stats_table(self) -> Table:
        """Build the statistics summary table."""
        table = Table(
            title="📊 Bot Statistics",
            box=box.ROUNDED,
            border_style="bright_cyan",
            show_header=True,
            header_style="bold bright_white",
        )
        table.add_column("Metric", style="bright_cyan", width=20)
        table.add_column("Value", style="bright_white", justify="right", width=15)

        table.add_row("⏰ Uptime", self.stats.uptime)
        table.add_row("📊 Total Jobs", str(self.stats.total_jobs))
        table.add_row("✅ Completed", f"[green]{self.stats.completed_jobs}[/green]")
        table.add_row("❌ Failed", f"[red]{self.stats.failed_jobs}[/red]")
        table.add_row("⚡ Active Jobs", f"[yellow]{self.stats.active_jobs}[/yellow]")
        table.add_row("📋 Queue Size", f"[magenta]{self.worker_pool.queue_size}[/magenta]")
        table.add_row("🎯 Success Rate", f"{self.stats.success_rate:.1f}%")
        table.add_row(
            "💾 Data Processed",
            format_bytes(self.stats.total_bytes_processed),
        )
        return table

    def _build_banner(self) -> Panel:
        """Build the ghost watermark X banner."""
        banner_text = Text()
        banner_text.append("  🎬 GHOST WATERMARK X 🎬  \n", style="bold bright_white")
        banner_text.append("  Production Watermark Bot  \n", style="dim")
        banner_text.append(f"  Python 3.11+ | Telethon | FFmpeg  ", style="dim cyan")

        return Panel(
            banner_text,
            box=box.DOUBLE,
            border_style="bright_magenta",
            padding=(0, 2),
        )

    def print_startup(self) -> None:
        """Print beautiful startup banner to terminal."""
        console.print("\n")
        console.print(
            Panel(
                "[bold bright_magenta]"
                "╔══════════════════════════════════════╗\n"
                "║   🎬  GHOST WATERMARK X  🎬          ║\n"
                "║   Production Telegram Bot v2.0.0     ║\n"
                "║   Fully Async | FFmpeg | Telethon    ║\n"
                "╚══════════════════════════════════════╝"
                "[/bold bright_magenta]",
                box=box.HEAVY,
                border_style="bright_cyan",
                padding=(1, 4),
            )
        )
        console.print("\n")


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# MESSAGE BUILDERS - Telegram UI Strings
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
class MessageBuilder:
    """Builds all formatted Telegram bot response messages."""

    @staticmethod
    def start_message(user_name: str) -> str:
        return (
            f"🎬 **Welcome to GHOST WATERMARK X, {user_name}!**\n"
            f"━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━\n\n"
            f"The most advanced Telegram watermark bot.\n\n"
            f"**🔥 Features:**\n"
            f"• 15 unique watermark modes\n"
            f"• Moving, bouncing, rotating watermarks\n"
            f"• Full video & image support\n"
            f"• Dynamic opacity & animations\n"
            f"• Professional FFmpeg processing\n\n"
            f"**🚀 Quick Start:**\n"
            f"1. Configure your watermark: /watermark\n"
            f"2. Send any video or photo\n"
            f"3. Receive watermarked media!\n\n"
            f"Type /help for all commands."
        )

    @staticmethod
    def help_message() -> str:
        return (
            f"🎬 **GHOST WATERMARK X - Help**\n"
            f"━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━\n\n"
            f"**📋 Commands:**\n\n"
            f"`/start` — Welcome message\n"
            f"`/help` — This help message\n"
            f"`/ping` — Check bot latency\n"
            f"`/stats` — Bot statistics\n"
            f"`/watermark [text]` — Set watermark text\n"
            f"`/mode [mode]` — Set watermark mode\n"
            f"`/opacity [0.0-1.0]` — Set opacity\n"
            f"`/speed [1-10]` — Set motion speed\n"
            f"`/font [size]` — Set font size\n"
            f"`/position [pos]` — Set position\n"
            f"`/rotate [speed]` — Set rotation speed\n"
            f"`/queue` — View current queue\n"
            f"`/workers` — Worker pool status\n\n"
            f"**🎭 Watermark Modes:**\n\n"
            f"`static_text` — Fixed text\n"
            f"`bouncing` — DVD-logo bounce 🏓\n"
            f"`floating` — Sine wave motion 🌊\n"
            f"`rotating` — Spinning watermark 🔄\n"
            f"`scrolling` — News ticker ⬅️\n"
            f"`animated_moving` — Left-to-right\n"
            f"`diagonal` — Diagonal movement\n"
            f"`fullscreen` — Large sweeping text\n"
            f"`dynamic_opacity` — Pulsing opacity\n"
            f"`tiled` — Repeating pattern\n"
            f"`corner` — Corner placement\n"
            f"`cinematic` — Letterbox style 🎞️\n"
            f"`multi_layer` — Multiple layers\n"
            f"`transparent` — Ghost effect 👻\n"
            f"`static_image` — Image watermark\n\n"
            f"**📍 Positions:**\n"
            f"`top_left` `top_right` `bottom_left` `bottom_right` `center`\n\n"
            f"**📹 Supported Formats:**\n"
            f"MP4, MKV, MOV, AVI, WEBM, JPG, PNG, WebP\n\n"
            f"Just send a video or photo to get started!"
        )

    @staticmethod
    def mode_list_message() -> str:
        modes = "\n".join(
            f"  • `{m.value}`" for m in WatermarkMode
        )
        return (
            f"🎭 **Watermark Modes**\n"
            f"━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━\n\n"
            f"Available modes:\n{modes}\n\n"
            f"Usage: `/mode bouncing`"
        )

    @staticmethod
    def config_message(cfg: WatermarkConfig) -> str:
        return (
            f"⚙️ **Your Watermark Configuration**\n"
            f"━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━\n\n"
            f"📝 **Text:** `{cfg.text}`\n"
            f"🎭 **Mode:** `{cfg.mode.value}`\n"
            f"👁️ **Opacity:** `{cfg.opacity:.2f}`\n"
            f"⚡ **Speed:** `{cfg.speed:.1f}`\n"
            f"📐 **Font Size:** `{cfg.font_size}`\n"
            f"🎨 **Color:** `{cfg.color}`\n"
            f"📍 **Position:** `{cfg.position.value}`\n"
            f"🔄 **Rotation Speed:** `{cfg.rotation_speed:.1f}`\n"
            f"🌊 **Float Amplitude:** `{cfg.float_amplitude:.0f}px`\n"
            f"💡 **Shadow:** `{'✅' if cfg.shadow else '❌'}`\n"
            f"📊 **Scale:** `{cfg.scale:.1f}`\n\n"
            f"Send a video/photo to apply this watermark!"
        )

    @staticmethod
    def stats_message(stats: BotStats, queue_size: int, worker_count: int) -> str:
        return (
            f"📊 **GHOST WATERMARK X - Stats**\n"
            f"━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━\n\n"
            f"⏰ **Uptime:** `{stats.uptime}`\n"
            f"📋 **Total Jobs:** `{stats.total_jobs}`\n"
            f"✅ **Completed:** `{stats.completed_jobs}`\n"
            f"❌ **Failed:** `{stats.failed_jobs}`\n"
            f"⚡ **Active:** `{stats.active_jobs}`\n"
            f"📬 **Queue:** `{queue_size}`\n"
            f"👷 **Workers:** `{worker_count}`\n"
            f"🎯 **Success Rate:** `{stats.success_rate:.1f}%`\n"
            f"💾 **Data Processed:** `{format_bytes(stats.total_bytes_processed)}`\n"
        )


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# GHOST WATERMARK BOT - Main Application Class
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
class GhostWatermarkBot:
    """
    Main bot application orchestrating all components.
    
    Integrates:
    - Telethon client
    - Worker pool
    - FFmpeg engine
    - Config manager
    - Media processor
    - Terminal dashboard
    
    Architecture: Event-driven with async worker pool
    """

    def __init__(self, bot_config: BotConfig):
        self.config = bot_config
        self.stats = BotStats()

        # Initialize Telethon client
        self.client = TelegramClient(
            "ghost_watermark_bot",
            bot_config.api_id,
            bot_config.api_hash,
        )

        # Initialize all subsystems
        self.ffmpeg = FFmpegEngine(bot_config)
        self.config_manager = ConfigManager(bot_config.config_file)
        self.stats = BotStats()

        self.media_processor = MediaProcessor(
            client=self.client,
            bot_config=bot_config,
            ffmpeg_engine=self.ffmpeg,
            stats=self.stats,
        )

        self.worker_pool = WorkerPool(
            worker_count=bot_config.worker_count,
            process_func=self.media_processor.process_job,
            max_queue_size=bot_config.max_queue_size,
        )

        self.dashboard = TerminalDashboard(self.stats, self.worker_pool)
        self.msg = MessageBuilder()

        # Rate limiting per user (user_id -> last_request_time)
        self._user_cooldowns: Dict[int, float] = defaultdict(float)
        self._cooldown_seconds = 5.0

    def _is_on_cooldown(self, user_id: int) -> bool:
        """Check if user is on command cooldown."""
        return (time.time() - self._user_cooldowns[user_id]) < self._cooldown_seconds

    def _update_cooldown(self, user_id: int) -> None:
        """Update user's last request time."""
        self._user_cooldowns[user_id] = time.time()

    def _detect_media_type(self, message: types.Message) -> Optional[MediaType]:
        """Detect the type of media in a message."""
        if message.photo:
            return MediaType.PHOTO
        if message.document:
            # Check if it's a video document
            for attr in message.document.attributes:
                if isinstance(attr, DocumentAttributeVideo):
                    return MediaType.VIDEO
            # Check MIME type for video
            mime = getattr(message.document, "mime_type", "")
            if mime.startswith("video/"):
                return MediaType.VIDEO
            if mime.startswith("image/"):
                return MediaType.PHOTO
            return MediaType.DOCUMENT
        return None

    def _get_file_info(
        self, message: types.Message
    ) -> Tuple[str, int]:
        """Extract filename and file size from a message."""
        file_name = "unknown_file"
        file_size = 0

        if message.photo:
            file_name = f"photo_{int(time.time())}.jpg"
            # Photo size is in the largest PhotoSize
            if hasattr(message.photo, "sizes") and message.photo.sizes:
                file_size = getattr(message.photo.sizes[-1], "size", 0)
        elif message.document:
            doc = message.document
            file_size = getattr(doc, "size", 0)
            for attr in doc.attributes:
                if isinstance(attr, DocumentAttributeFilename):
                    file_name = attr.file_name
                    break
            else:
                mime = getattr(doc, "mime_type", "bin")
                ext = mime.split("/")[-1] if "/" in mime else "bin"
                file_name = f"document_{int(time.time())}.{ext}"

        return file_name, file_size

    def register_handlers(self) -> None:
        """Register all Telegram event handlers."""

        # ── /start ────────────────────────────────────────────────────────────
        @self.client.on(events.NewMessage(pattern="/start"))
        async def handle_start(event: events.NewMessage.Event) -> None:
            user = await event.get_sender()
            name = user.first_name or "User"
            await event.reply(
                self.msg.start_message(name), parse_mode="md"
            )
            logger.info(f"[info]/start from {user.id} ({name})[/info]")

        # ── /help ─────────────────────────────────────────────────────────────
        @self.client.on(events.NewMessage(pattern="/help"))
        async def handle_help(event: events.NewMessage.Event) -> None:
            await event.reply(self.msg.help_message(), parse_mode="md")

        # ── /ping ─────────────────────────────────────────────────────────────
        @self.client.on(events.NewMessage(pattern="/ping"))
        async def handle_ping(event: events.NewMessage.Event) -> None:
            start = time.perf_counter()
            msg = await event.reply("🏓 Measuring latency...")
            elapsed = (time.perf_counter() - start) * 1000
            await msg.edit(
                f"🏓 **Pong!**\n"
                f"⚡ Latency: `{elapsed:.1f}ms`\n"
                f"🟢 Bot is online and operational",
                parse_mode="md",
            )

        # ── /stats ────────────────────────────────────────────────────────────
        @self.client.on(events.NewMessage(pattern="/stats"))
        async def handle_stats(event: events.NewMessage.Event) -> None:
            await event.reply(
                self.msg.stats_message(
                    self.stats,
                    self.worker_pool.queue_size,
                    self.config.worker_count,
                ),
                parse_mode="md",
            )

        # ── /watermark ────────────────────────────────────────────────────────
        @self.client.on(events.NewMessage(pattern=r"/watermark(.*)"))
        async def handle_watermark(event: events.NewMessage.Event) -> None:
            user_id = event.sender_id
            args = event.pattern_match.group(1).strip()

            if args:
                # Set new watermark text
                cfg = await self.config_manager.update_user_config(
                    user_id, text=args
                )
                await event.reply(
                    f"✅ **Watermark text set:**\n`{args}`\n\n"
                    f"Send a video/photo to apply it!",
                    parse_mode="md",
                )
            else:
                # Show current config
                cfg = self.config_manager.get_user_config(user_id)
                await event.reply(
                    self.msg.config_message(cfg), parse_mode="md"
                )

        # ── /mode ─────────────────────────────────────────────────────────────
        @self.client.on(events.NewMessage(pattern=r"/mode(.*)"))
        async def handle_mode(event: events.NewMessage.Event) -> None:
            user_id = event.sender_id
            args = event.pattern_match.group(1).strip().lower()

            if not args:
                await event.reply(
                    self.msg.mode_list_message(), parse_mode="md"
                )
                return

            # Validate mode
            valid_modes = {m.value: m for m in WatermarkMode}
            if args not in valid_modes:
                await event.reply(
                    f"❌ Unknown mode: `{args}`\n\n"
                    f"Valid modes:\n"
                    + "\n".join(f"  • `{m}`" for m in valid_modes),
                    parse_mode="md",
                )
                return

            mode = valid_modes[args]
            await self.config_manager.update_user_config(user_id, mode=mode)
            await event.reply(
                f"✅ **Watermark mode set:** `{args}`",
                parse_mode="md",
            )

        # ── /opacity ──────────────────────────────────────────────────────────
        @self.client.on(events.NewMessage(pattern=r"/opacity(.*)"))
        async def handle_opacity(event: events.NewMessage.Event) -> None:
            user_id = event.sender_id
            args = event.pattern_match.group(1).strip()

            try:
                opacity = float(args)
                if not (0.0 <= opacity <= 1.0):
                    raise ValueError("Out of range")
            except ValueError:
                await event.reply(
                    "❌ Please provide a value between 0.0 and 1.0\n"
                    "Example: `/opacity 0.7`",
                    parse_mode="md",
                )
                return

            await self.config_manager.update_user_config(
                user_id, opacity=opacity
            )
            await event.reply(
                f"✅ **Opacity set:** `{opacity:.2f}`", parse_mode="md"
            )

        # ── /speed ────────────────────────────────────────────────────────────
        @self.client.on(events.NewMessage(pattern=r"/speed(.*)"))
        async def handle_speed(event: events.NewMessage.Event) -> None:
            user_id = event.sender_id
            args = event.pattern_match.group(1).strip()

            try:
                speed = float(args)
                if not (0.1 <= speed <= 20.0):
                    raise ValueError("Out of range")
            except ValueError:
                await event.reply(
                    "❌ Please provide a speed between 0.1 and 20.0\n"
                    "Example: `/speed 3.0`",
                    parse_mode="md",
                )
                return

            await self.config_manager.update_user_config(user_id, speed=speed)
            await event.reply(
                f"✅ **Speed set:** `{speed:.1f}`", parse_mode="md"
            )

        # ── /font ─────────────────────────────────────────────────────────────
        @self.client.on(events.NewMessage(pattern=r"/font(.*)"))
        async def handle_font(event: events.NewMessage.Event) -> None:
            user_id = event.sender_id
            args = event.pattern_match.group(1).strip()

            try:
                size = int(args)
                if not (10 <= size <= 200):
                    raise ValueError("Out of range")
            except ValueError:
                await event.reply(
                    "❌ Please provide a font size between 10 and 200\n"
                    "Example: `/font 48`",
                    parse_mode="md",
                )
                return

            await self.config_manager.update_user_config(
                user_id, font_size=size
            )
            await event.reply(
                f"✅ **Font size set:** `{size}px`", parse_mode="md"
            )

        # ── /position ─────────────────────────────────────────────────────────
        @self.client.on(events.NewMessage(pattern=r"/position(.*)"))
        async def handle_position(event: events.NewMessage.Event) -> None:
            user_id = event.sender_id
            args = event.pattern_match.group(1).strip().lower()

            valid = {p.value: p for p in CornerPosition}
            if args not in valid:
                await event.reply(
                    f"❌ Unknown position: `{args}`\n\n"
                    f"Valid positions:\n"
                    + "\n".join(f"  • `{p}`" for p in valid),
                    parse_mode="md",
                )
                return

            await self.config_manager.update_user_config(
                user_id, position=valid[args]
            )
            await event.reply(
                f"✅ **Position set:** `{args}`", parse_mode="md"
            )

        # ── /rotate ───────────────────────────────────────────────────────────
        @self.client.on(events.NewMessage(pattern=r"/rotate(.*)"))
        async def handle_rotate(event: events.NewMessage.Event) -> None:
            user_id = event.sender_id
            args = event.pattern_match.group(1).strip()

            try:
                rot_speed = float(args)
                if not (0.0 <= rot_speed <= 50.0):
                    raise ValueError("Out of range")
            except ValueError:
                await event.reply(
                    "❌ Please provide rotation speed between 0.0 and 50.0\n"
                    "Example: `/rotate 3.0`",
                    parse_mode="md",
                )
                return

            await self.config_manager.update_user_config(
                user_id, rotation_speed=rot_speed
            )
            await event.reply(
                f"✅ **Rotation speed set:** `{rot_speed:.1f}°/frame`",
                parse_mode="md",
            )

        # ── /queue ────────────────────────────────────────────────────────────
        @self.client.on(events.NewMessage(pattern="/queue"))
        async def handle_queue(event: events.NewMessage.Event) -> None:
            q_size = self.worker_pool.queue_size
            active = self.worker_pool.active_count
            await event.reply(
                f"📋 **Queue Status**\n"
                f"━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━\n\n"
                f"📬 **Waiting:** `{q_size}`\n"
                f"⚡ **Processing:** `{active}`\n"
                f"👷 **Workers:** `{self.config.worker_count}`\n"
                f"📊 **Total Capacity:** `{self.config.max_queue_size}`",
                parse_mode="md",
            )

        # ── /workers ──────────────────────────────────────────────────────────
        @self.client.on(events.NewMessage(pattern="/workers"))
        async def handle_workers(event: events.NewMessage.Event) -> None:
            active = self.worker_pool.active_count
            total = self.config.worker_count
            idle = total - active
            gpu_status = "✅ Available" if self.ffmpeg.gpu_available else "❌ CPU Only"
            await event.reply(
                f"👷 **Worker Pool Status**\n"
                f"━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━\n\n"
                f"👷 **Total Workers:** `{total}`\n"
                f"⚡ **Active Workers:** `{active}`\n"
                f"💤 **Idle Workers:** `{idle}`\n"
                f"🎮 **GPU Encoder:** {gpu_status}\n"
                f"🔧 **FFmpeg:** `{self.config.ffmpeg_path}`",
                parse_mode="md",
            )

        # ── MEDIA HANDLER (Videos and Photos) ────────────────────────────────
        @self.client.on(
            events.NewMessage(func=lambda e: e.media is not None and not e.text.startswith("/"))
        )
        async def handle_media(event: events.NewMessage.Event) -> None:
            """
            Main media handler - processes all incoming videos and photos.
            
            Validates the media, checks file size limits, creates a job,
            and submits it to the worker pool for async processing.
            """
            user_id = event.sender_id
            chat_id = event.chat_id
            message_id = event.id

            # ── Detect media type ─────────────────────────────────────────────
            media_type = self._detect_media_type(event.message)
            if media_type is None:
                # Not a supported media type (could be sticker, audio, etc.)
                return

            # ── Check user cooldown ───────────────────────────────────────────
            if self._is_on_cooldown(user_id):
                await event.reply(
                    "⏳ Please wait a few seconds before sending another file.",
                    parse_mode="md",
                )
                return
            self._update_cooldown(user_id)

            # ── Extract file info ─────────────────────────────────────────────
            file_name, file_size = self._get_file_info(event.message)
            max_bytes = self.config.max_file_size_mb * 1024 * 1024

            # ── Check file size ───────────────────────────────────────────────
            if file_size > max_bytes:
                await event.reply(
                    f"❌ **File too large!**\n"
                    f"📦 Your file: `{format_bytes(file_size)}`\n"
                    f"📏 Maximum: `{format_bytes(max_bytes)}`",
                    parse_mode="md",
                )
                return

            # ── Get user watermark config ─────────────────────────────────────
            wm_config = self.config_manager.get_user_config(user_id)

            # ── Create processing job ─────────────────────────────────────────
            job = ProcessingJob(
                job_id=str(uuid.uuid4()),
                user_id=user_id,
                chat_id=chat_id,
                message_id=message_id,
                media_type=media_type,
                file_name=file_name,
                file_size=file_size,
                watermark_config=wm_config,
            )

            # ── Submit to worker pool ─────────────────────────────────────────
            queued = await self.worker_pool.submit(job)
            self.stats.total_jobs += 1
            self.stats.active_jobs += 1

            if not queued:
                self.stats.active_jobs -= 1
                await event.reply(
                    "❌ **Queue is full!**\n"
                    "Please try again in a few minutes.\n"
                    f"Current queue size: `{self.worker_pool.queue_size}`",
                    parse_mode="md",
                )
                return

            q_pos = self.worker_pool.queue_size
            logger.info(
                f"[queue]New job {job.job_id[:8]} queued "
                f"(user={user_id}, file={file_name}, "
                f"size={format_bytes(file_size)})[/queue]"
            )

    async def start(self) -> None:
        """
        Initialize and start the entire bot system.
        
        Startup sequence:
        1. Load configuration
        2. Ensure temp directories exist
        3. Connect to Telegram
        4. Start worker pool
        5. Register event handlers
        6. Run until disconnected
        """
        # Print startup banner
        self.dashboard.print_startup()

        # Load user configurations
        await self.config_manager.load()

        # Ensure temp directory exists
        await ensure_dir(self.config.temp_dir)
        logger.info(f"[info]Temp directory: {self.config.temp_dir}[/info]")

        # Connect to Telegram
        logger.info("[info]Connecting to Telegram...[/info]")
        await self.client.start(bot_token=self.config.bot_token)

        # Get bot info
        me = await self.client.get_me()
        logger.info(
            f"[success]Connected as @{me.username} (ID: {me.id})[/success]"
        )

        # Start worker pool
        await self.worker_pool.start()

        # Register all event handlers
        self.register_handlers()

        console.print(
            Panel(
                f"[bold green]✅ GHOST WATERMARK X is ONLINE![/bold green]\n"
                f"[cyan]Bot: @{me.username}[/cyan]\n"
                f"[cyan]Workers: {self.config.worker_count}[/cyan]\n"
                f"[cyan]Queue Capacity: {self.config.max_queue_size}[/cyan]\n"
                f"[cyan]GPU: {'✅' if self.ffmpeg.gpu_available else '❌ CPU'}[/cyan]",
                box=box.ROUNDED,
                border_style="green",
            )
        )

        # Run the bot
        await self.client.run_until_disconnected()

    async def stop(self) -> None:
        """Gracefully shut down the bot."""
        logger.info("[warning]Shutting down Ghost Watermark X...[/warning]")
        await self.worker_pool.stop()
        await self.client.disconnect()
        logger.info("[success]Shutdown complete[/success]")


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# CONFIGURATION LOADER - .env and config.json integration
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
def load_bot_config() -> BotConfig:
    """
    Load BotConfig from environment variables and optional config.json.
    
    Priority order:
    1. Environment variables (.env file)
    2. config.json file
    3. Hardcoded defaults in BotConfig dataclass
    """
    cfg = BotConfig()

    # Load from environment variables
    cfg.api_id = int(os.getenv("API_ID", str(cfg.api_id)))
    cfg.api_hash = os.getenv("API_HASH", cfg.api_hash)
    cfg.bot_token = os.getenv("BOT_TOKEN", cfg.bot_token)
    cfg.worker_count = int(os.getenv("WORKER_COUNT", str(cfg.worker_count)))
    cfg.max_queue_size = int(os.getenv("MAX_QUEUE_SIZE", str(cfg.max_queue_size)))
    cfg.max_file_size_mb = int(os.getenv("MAX_FILE_SIZE_MB", str(cfg.max_file_size_mb)))
    cfg.temp_dir = os.getenv("TEMP_DIR", cfg.temp_dir)
    cfg.log_level = os.getenv("LOG_LEVEL", cfg.log_level)
    cfg.ffmpeg_path = os.getenv("FFMPEG_PATH", cfg.ffmpeg_path)
    cfg.ffprobe_path = os.getenv("FFPROBE_PATH", cfg.ffprobe_path)
    cfg.use_gpu = os.getenv("USE_GPU", "false").lower() in ("true", "1", "yes")

    # Load from config.json if exists
    if os.path.exists("config.json"):
        try:
            with open("config.json", "r") as f:
                json_cfg = json.load(f)
            for key, value in json_cfg.items():
                if hasattr(cfg, key):
                    setattr(cfg, key, value)
            logger.info("[info]Loaded additional config from config.json[/info]")
        except Exception as e:
            logger.warning(f"[yellow]config.json load error: {e}[/yellow]")

    return cfg


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# SIGNAL HANDLERS - Graceful Shutdown
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
_bot_instance: Optional[GhostWatermarkBot] = None


def _handle_signal(sig: int, frame: Any) -> None:
    """Handle SIGINT/SIGTERM for graceful shutdown."""
    logger.info(
        f"[warning]Received signal {sig}, initiating graceful shutdown...[/warning]"
    )
    if _bot_instance:
        loop = asyncio.get_event_loop()
        loop.create_task(_bot_instance.stop())


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# MAIN ENTRY POINT
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
async def main() -> None:
    """
    Main async entry point.
    
    Loads configuration, initializes bot, registers signal handlers,
    and runs the bot until termination.
    """
    global _bot_instance, logger

    # Setup logging first
    logger = setup_logging(os.getenv("LOG_LEVEL", "INFO"))

    # Load configuration
    bot_config = load_bot_config()

    # Validate required credentials
    if not bot_config.bot_token:
        console.print("[error]❌ BOT_TOKEN is not set! Check your .env file.[/error]")
        sys.exit(1)
    if not bot_config.api_id or not bot_config.api_hash:
        console.print("[error]❌ API_ID or API_HASH is not set![/error]")
        sys.exit(1)

    # Create bot instance
    _bot_instance = GhostWatermarkBot(bot_config)

    # Register signal handlers for graceful shutdown
    signal.signal(signal.SIGINT, _handle_signal)
    signal.signal(signal.SIGTERM, _handle_signal)

    # Start the bot
    try:
        await _bot_instance.start()
    except KeyboardInterrupt:
        logger.info("[warning]KeyboardInterrupt received[/warning]")
    except Exception as e:
        logger.error(f"[error]Fatal error: {e}\n{traceback.format_exc()}[/error]")
    finally:
        if _bot_instance:
            await _bot_instance.stop()


if __name__ == "__main__":
    # Ensure Python 3.11+
    if sys.version_info < (3, 11):
        print("❌ Python 3.11+ is required!")
        print(f"Current version: {sys.version}")
        sys.exit(1)

    # Run the async main function
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        console.print("\n[bold red]👻 Ghost Watermark X stopped.[/bold red]")
    except Exception as e:
        console.print(f"\n[bold red]💀 Fatal error: {e}[/bold red]")
        sys.exit(1)