#!/bin/bash

# --- Color Definitions ---
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m' # No Color

echo -e "${GREEN}🚀 Preparing Backend...${NC}"

# Get the script's directory
SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"
PROJECT_ROOT="$SCRIPT_DIR/.."
BACKEND_DIR="$PROJECT_ROOT/backend"

cd "$BACKEND_DIR" || exit

# 1. Environment Variables Check
if [ ! -f .env ]; then
    echo -e "${YELLOW}⚠️  .env file not found in backend/. Copying from .env.example...${NC}"
    cp .env.example .env
fi

# Deep Check for placeholder values
PLACEHOLDERS=("your_api_key" "your_api_secret" "your-ngrok-url" "postgresql://user:password")
UNCONFIGURED=false

for placeholder in "${PLACEHOLDERS[@]}"; do
    if grep -q "$placeholder" .env; then
        UNCONFIGURED=true
        break
    fi
done

if [ "$UNCONFIGURED" = true ]; then
    echo -e "${RED}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
    echo -e "${RED}🚨 WARNING: BACKEND IS NOT CONFIGURED!${NC}"
    echo -e "${RED}Your .env file still contains placeholder values.${NC}"
    echo -e "${RED}Products will NOT sync and Shopify OAuth will fail.${NC}"
    echo -e "${RED}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
    echo -e "${YELLOW}Please edit: backend/.env${NC}"
    echo -e "${YELLOW}Then restart this script.${NC}"
    echo ""
    sleep 3
fi

# 2. Python Virtual Environment Check
if [ ! -d "venv" ]; then
    echo -e "${GREEN}📦 Virtual environment not found. Creating one...${NC}"
    python3 -m venv venv
    if [ $? -ne 0 ]; then
        echo -e "${RED}❌ Failed to create virtual environment. Ensure python3 is installed.${NC}"
        exit 1
    fi
    
    source venv/bin/activate
    echo -e "${GREEN}📥 Installing Python dependencies...${NC}"
    pip install --upgrade pip
    pip install -r requirements.txt
else
    echo -e "${GREEN}✅ Virtual environment found. Activating...${NC}"
    source venv/bin/activate
fi

# 3. Start the Server
echo -e "${GREEN}🔥 Starting FastAPI Backend on http://127.0.0.1:8000...${NC}"
uvicorn main:app --reload --port 8000
