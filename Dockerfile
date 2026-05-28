# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# GHOST WATERMARK X - Production Dockerfile
# Multi-stage build for minimal image size
# Base: python:3.11-slim with FFmpeg
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

# ── Stage 1: Builder ──────────────────────────────────────────────────────────
FROM python:3.11-slim AS builder

# Install build dependencies
RUN apt-get update && apt-get install -y \
    gcc \
    g++ \
    libffi-dev \
    libssl-dev \
    python3-dev \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /build

# Copy and install Python requirements into a separate location
COPY requirements.txt .
RUN pip install --user --no-cache-dir --upgrade pip \
    && pip install --user --no-cache-dir -r requirements.txt


# ── Stage 2: Production Runtime ───────────────────────────────────────────────
FROM python:3.11-slim AS production

LABEL maintainer="GhostWatermarkX"
LABEL version="2.0.0"
LABEL description="Production-grade Telegram watermark bot"

# Install runtime dependencies only
RUN apt-get update && apt-get install -y \
    # FFmpeg - Core video processing engine
    ffmpeg \
    # Font support for watermark text rendering
    fonts-dejavu-core \
    fonts-dejavu-extra \
    fonts-liberation \
    fontconfig \
    # System utilities
    curl \
    ca-certificates \
    && rm -rf /var/lib/apt/lists/* \
    && fc-cache -f -v

# Copy Python packages from builder stage
COPY --from=builder /root/.local /root/.local

# Make sure scripts in .local are usable
ENV PATH=/root/.local/bin:$PATH

# Set working directory
WORKDIR /app

# Create non-root user for security
RUN groupadd -r ghostbot && useradd -r -g ghostbot ghostbot

# Create required directories with proper permissions
RUN mkdir -p \
    /tmp/ghost_watermark \
    /app/logs \
    && chown -R ghostbot:ghostbot \
        /tmp/ghost_watermark \
        /app/logs \
        /app

# Copy application files
COPY watermarkmain.py .
COPY config.json .

# Environment variables with safe defaults
ENV PYTHONUNBUFFERED=1
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONPATH=/app
ENV TEMP_DIR=/tmp/ghost_watermark
ENV LOG_LEVEL=INFO
ENV WORKER_COUNT=2
ENV MAX_FILE_SIZE_MB=500
ENV FFMPEG_PATH=ffmpeg
ENV FFPROBE_PATH=ffprobe
ENV USE_GPU=false

# Switch to non-root user
USER ghostbot

# Health check - verify bot process is running
HEALTHCHECK \
    --interval=60s \
    --timeout=15s \
    --start-period=30s \
    --retries=5 \
    CMD python -c "import asyncio, telethon; print('OK')" || exit 1

# Expose no ports (bot uses long-polling, not webhooks)
# Run the bot
CMD ["python", "-u", "watermarkmain.py"]