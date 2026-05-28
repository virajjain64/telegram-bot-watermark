#!/usr/bin/env bash
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# GHOST WATERMARK X - Health Check Script
# Can be used as a cron job to auto-restart the bot if it crashes
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

LOG_FILE="/var/log/ghost_watermark_health.log"
TIMESTAMP=$(date '+%Y-%m-%d %H:%M:%S')

check_bot() {
    if pgrep -f "watermarkmain.py" > /dev/null 2>&1; then
        echo "[$TIMESTAMP] ✅ Bot is running (PID: $(pgrep -f watermarkmain.py))" >> "$LOG_FILE"
        return 0
    else
        echo "[$TIMESTAMP] ❌ Bot is NOT running! Attempting restart..." >> "$LOG_FILE"
        return 1
    fi
}

restart_bot() {
    if systemctl is-enabled --quiet ghost_watermark_x 2>/dev/null; then
        systemctl restart ghost_watermark_x
        sleep 5
        if pgrep -f "watermarkmain.py" > /dev/null 2>&1; then
            echo "[$TIMESTAMP] ✅ Bot restarted via systemd" >> "$LOG_FILE"
        else
            echo "[$TIMESTAMP] ❌ Systemd restart failed" >> "$LOG_FILE"
        fi
    else
        cd "$(dirname "$0")"
        source venv/bin/activate 2>/dev/null || true
        nohup python watermarkmain.py >> logs/bot.log 2>&1 &
        echo "[$TIMESTAMP] ✅ Bot restarted manually (PID: $!)" >> "$LOG_FILE"
    fi
}

if ! check_bot; then
    restart_bot
fi