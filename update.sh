#!/usr/bin/env bash
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# GHOST WATERMARK X - Update Script
# Updates dependencies and restarts the bot
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
set -euo pipefail

CYAN='\033[0;36m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m'

echo -e "${CYAN}🔄 Updating Ghost Watermark X...${NC}"

# Stop systemd service if running
if systemctl is-active --quiet ghost_watermark_x 2>/dev/null; then
    echo -e "${YELLOW}⏹️  Stopping bot service...${NC}"
    sudo systemctl stop ghost_watermark_x
fi

# Activate virtual environment
if [ -d "venv" ]; then
    source venv/bin/activate
fi

# Update pip
pip install --upgrade pip

# Update all dependencies
echo -e "${CYAN}📦 Updating dependencies...${NC}"
pip install --upgrade -r requirements.txt

echo -e "${GREEN}✅ Dependencies updated${NC}"

# Restart service if it was running
if systemctl is-enabled --quiet ghost_watermark_x 2>/dev/null; then
    echo -e "${CYAN}▶️  Restarting bot service...${NC}"
    sudo systemctl start ghost_watermark_x
    sleep 2
    if systemctl is-active --quiet ghost_watermark_x; then
        echo -e "${GREEN}✅ Bot restarted successfully${NC}"
    else
        echo -e "${RED}❌ Bot failed to restart, check: sudo journalctl -u ghost_watermark_x -n 50${NC}"
    fi
else
    echo -e "${YELLOW}ℹ️  Start bot manually: python watermarkmain.py${NC}"
fi

echo -e "${GREEN}✅ Update complete!${NC}"