#!/usr/bin/env bash
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# GHOST WATERMARK X - Automated Setup Script
# Supports: Ubuntu 20.04+, Debian 11+, macOS 12+
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
set -euo pipefail

# ── Color codes ───────────────────────────────────────────────────────────────
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
CYAN='\033[0;36m'
MAGENTA='\033[0;35m'
BOLD='\033[1m'
NC='\033[0m' # No Color

# ── Banner ────────────────────────────────────────────────────────────────────
echo -e "${MAGENTA}${BOLD}"
echo "╔══════════════════════════════════════════════════════╗"
echo "║         🎬  GHOST WATERMARK X  🎬                   ║"
echo "║         Automated Setup Script v2.0.0               ║"
echo "╚══════════════════════════════════════════════════════╝"
echo -e "${NC}"

# ── OS Detection ─────────────────────────────────────────────────────────────
detect_os() {
    if [[ "$OSTYPE" == "linux-gnu"* ]]; then
        if command -v apt-get &>/dev/null; then
            OS="debian"
        elif command -v dnf &>/dev/null; then
            OS="fedora"
        elif command -v yum &>/dev/null; then
            OS="centos"
        else
            OS="linux"
        fi
    elif [[ "$OSTYPE" == "darwin"* ]]; then
        OS="macos"
    else
        echo -e "${RED}❌ Unsupported OS: $OSTYPE${NC}"
        exit 1
    fi
    echo -e "${CYAN}📦 Detected OS: ${BOLD}$OS${NC}"
}

# ── Check Python Version ──────────────────────────────────────────────────────
check_python() {
    echo -e "\n${CYAN}🐍 Checking Python version...${NC}"
    
    PYTHON_CMD=""
    for cmd in python3.11 python3 python; do
        if command -v "$cmd" &>/dev/null; then
            VERSION=$("$cmd" --version 2>&1 | grep -oP '\d+\.\d+')
            MAJOR=$(echo "$VERSION" | cut -d. -f1)
            MINOR=$(echo "$VERSION" | cut -d. -f2)
            if [ "$MAJOR" -ge 3 ] && [ "$MINOR" -ge 11 ]; then
                PYTHON_CMD="$cmd"
                echo -e "${GREEN}✅ Found Python $VERSION at $(which $cmd)${NC}"
                break
            fi
        fi
    done
    
    if [ -z "$PYTHON_CMD" ]; then
        echo -e "${RED}❌ Python 3.11+ not found!${NC}"
        install_python
    fi
}

# ── Install Python 3.11 ───────────────────────────────────────────────────────
install_python() {
    echo -e "${YELLOW}📥 Installing Python 3.11...${NC}"
    case $OS in
        debian)
            sudo apt-get update
            sudo apt-get install -y software-properties-common
            sudo add-apt-repository -y ppa:deadsnakes/ppa
            sudo apt-get update
            sudo apt-get install -y python3.11 python3.11-venv python3.11-dev
            PYTHON_CMD="python3.11"
            ;;
        fedora)
            sudo dnf install -y python3.11 python3.11-devel
            PYTHON_CMD="python3.11"
            ;;
        macos)
            brew install python@3.11
            PYTHON_CMD="python3.11"
            ;;
        *)
            echo -e "${RED}❌ Please install Python 3.11 manually${NC}"
            exit 1
            ;;
    esac
    echo -e "${GREEN}✅ Python 3.11 installed${NC}"
}

# ── Install FFmpeg ─────────────────────────────────────────────────────────────
install_ffmpeg() {
    echo -e "\n${CYAN}🎬 Installing FFmpeg...${NC}"
    
    if command -v ffmpeg &>/dev/null; then
        FFMPEG_VER=$(ffmpeg -version 2>&1 | head -1)
        echo -e "${GREEN}✅ FFmpeg already installed: $FFMPEG_VER${NC}"
        return
    fi
    
    case $OS in
        debian)
            sudo apt-get update
            sudo apt-get install -y ffmpeg
            ;;
        fedora)
            sudo dnf install -y \
                https://download1.rpmfusion.org/free/fedora/rpmfusion-free-release-$(rpm -E %fedora).noarch.rpm
            sudo dnf install -y ffmpeg
            ;;
        centos)
            sudo yum install -y epel-release
            sudo yum install -y ffmpeg
            ;;
        macos)
            if ! command -v brew &>/dev/null; then
                echo -e "${YELLOW}Installing Homebrew first...${NC}"
                /bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"
            fi
            brew install ffmpeg
            ;;
        *)
            echo -e "${RED}❌ Please install FFmpeg manually from https://ffmpeg.org${NC}"
            exit 1
            ;;
    esac
    
    echo -e "${GREEN}✅ FFmpeg installed: $(ffmpeg -version 2>&1 | head -1)${NC}"
}

# ── Install System Fonts ──────────────────────────────────────────────────────
install_fonts() {
    echo -e "\n${CYAN}🔤 Installing fonts...${NC}"
    case $OS in
        debian)
            sudo apt-get install -y \
                fonts-dejavu-core \
                fonts-dejavu-extra \
                fonts-liberation \
                fontconfig
            sudo fc-cache -f -v
            ;;
        fedora|centos)
            sudo dnf install -y \
                dejavu-sans-fonts \
                dejavu-serif-fonts \
                liberation-fonts
            ;;
        macos)
            echo -e "${GREEN}✅ macOS fonts already available${NC}"
            ;;
    esac
    echo -e "${GREEN}✅ Fonts installed${NC}"
}

# ── Create Virtual Environment ────────────────────────────────────────────────
create_venv() {
    echo -e "\n${CYAN}🐍 Creating virtual environment...${NC}"
    
    if [ -d "venv" ]; then
        echo -e "${YELLOW}⚠️  venv already exists, skipping...${NC}"
    else
        $PYTHON_CMD -m venv venv
        echo -e "${GREEN}✅ Virtual environment created${NC}"
    fi
    
    # Activate venv
    source venv/bin/activate
    
    # Upgrade pip
    pip install --upgrade pip wheel setuptools
    echo -e "${GREEN}✅ pip upgraded${NC}"
}

# ── Install Python Dependencies ───────────────────────────────────────────────
install_deps() {
    echo -e "\n${CYAN}📦 Installing Python dependencies...${NC}"
    
    if [ ! -f "requirements.txt" ]; then
        echo -e "${RED}❌ requirements.txt not found!${NC}"
        exit 1
    fi
    
    pip install --no-cache-dir -r requirements.txt
    echo -e "${GREEN}✅ All dependencies installed${NC}"
}

# ── Setup Environment File ─────────────────────────────────────────────────────
setup_env() {
    echo -e "\n${CYAN}⚙️  Setting up environment...${NC}"
    
    if [ -f ".env" ]; then
        echo -e "${YELLOW}⚠️  .env already exists, keeping existing config${NC}"
    else
        cp .env.example .env
        echo -e "${GREEN}✅ .env created from .env.example${NC}"
        echo -e "${YELLOW}⚠️  Please edit .env with your credentials!${NC}"
    fi
}

# ── Create Required Directories ───────────────────────────────────────────────
create_dirs() {
    echo -e "\n${CYAN}📁 Creating directories...${NC}"
    mkdir -p /tmp/ghost_watermark
    mkdir -p logs
    echo -e "${GREEN}✅ Directories created${NC}"
}

# ── Verify Installation ───────────────────────────────────────────────────────
verify_install() {
    echo -e "\n${CYAN}🔍 Verifying installation...${NC}"
    
    # Check FFmpeg
    if command -v ffmpeg &>/dev/null; then
        echo -e "${GREEN}✅ FFmpeg: $(ffmpeg -version 2>&1 | head -1 | cut -c1-50)${NC}"
    else
        echo -e "${RED}❌ FFmpeg not found${NC}"
    fi
    
    # Check FFprobe
    if command -v ffprobe &>/dev/null; then
        echo -e "${GREEN}✅ FFprobe: OK${NC}"
    else
        echo -e "${RED}❌ FFprobe not found${NC}"
    fi
    
    # Check Python packages
    source venv/bin/activate 2>/dev/null || true
    
    packages=("telethon" "aiofiles" "PIL" "rich" "dotenv")
    for pkg in "${packages[@]}"; do
        if $PYTHON_CMD -c "import $pkg" 2>/dev/null; then
            echo -e "${GREEN}✅ Python: $pkg${NC}"
        else
            echo -e "${RED}❌ Python: $pkg NOT FOUND${NC}"
        fi
    done
}

# ── Create systemd Service (Linux only) ──────────────────────────────────────
create_systemd_service() {
    if [[ "$OS" != "debian" && "$OS" != "fedora" && "$OS" != "centos" ]]; then
        return
    fi
    
    echo -e "\n${CYAN}🔧 Creating systemd service...${NC}"
    WORKING_DIR=$(pwd)
    USER_NAME=$(whoami)
    VENV_PYTHON="$WORKING_DIR/venv/bin/python"
    
    SERVICE_CONTENT="[Unit]
Description=Ghost Watermark X - Telegram Watermark Bot
After=network-online.target
Wants=network-online.target

[Service]
Type=simple
User=$USER_NAME
WorkingDirectory=$WORKING_DIR
Environment=\"PATH=$WORKING_DIR/venv/bin:/usr/local/bin:/usr/bin:/bin\"
ExecStart=$VENV_PYTHON watermarkmain.py
Restart=always
RestartSec=10
StandardOutput=journal
StandardError=journal
SyslogIdentifier=ghost_watermark_x

# Security hardening
NoNewPrivileges=yes
PrivateTmp=yes

[Install]
WantedBy=multi-user.target"
    
    echo "$SERVICE_CONTENT" | sudo tee /etc/systemd/system/ghost_watermark_x.service > /dev/null
    sudo systemctl daemon-reload
    echo -e "${GREEN}✅ Systemd service created${NC}"
    echo -e "${CYAN}   Start:   sudo systemctl start ghost_watermark_x${NC}"
    echo -e "${CYAN}   Enable:  sudo systemctl enable ghost_watermark_x${NC}"
    echo -e "${CYAN}   Logs:    sudo journalctl -u ghost_watermark_x -f${NC}"
}

# ── Print Final Instructions ──────────────────────────────────────────────────
print_instructions() {
    echo -e "\n${MAGENTA}${BOLD}"
    echo "╔══════════════════════════════════════════════════════╗"
    echo "║           ✅  SETUP COMPLETE!                       ║"
    echo "╚══════════════════════════════════════════════════════╝"
    echo -e "${NC}"
    
    echo -e "${CYAN}📋 Next Steps:${NC}\n"
    echo -e "  1. ${YELLOW}Edit your .env file:${NC}"
    echo -e "     ${BOLD}nano .env${NC}"
    echo ""
    echo -e "  2. ${YELLOW}Activate venv:${NC}"
    echo -e "     ${BOLD}source venv/bin/activate${NC}"
    echo ""
    echo -e "  3. ${YELLOW}Start the bot:${NC}"
    echo -e "     ${BOLD}python watermarkmain.py${NC}"
    echo ""
    echo -e "  4. ${YELLOW}Or use systemd (Linux):${NC}"
    echo -e "     ${BOLD}sudo systemctl start ghost_watermark_x${NC}"
    echo ""
    echo -e "${GREEN}🎬 Ghost Watermark X is ready to go!${NC}\n"
}

# ── Main Execution ────────────────────────────────────────────────────────────
main() {
    detect_os
    check_python
    install_ffmpeg
    install_fonts
    create_venv
    install_deps
    setup_env
    create_dirs
    verify_install
    create_systemd_service
    print_instructions
}

main "$@"