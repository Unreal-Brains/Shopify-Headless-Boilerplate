#!/bin/bash

# --- Color Definitions ---
PURPLE='\033[0;35m'
RED='\033[0;31m'
NC='\033[0m'

echo -e "${PURPLE}🌐 Preparing ngrok tunnel...${NC}"

# Check if ngrok is installed
if ! command -v ngrok &> /dev/null
then
    echo -e "${RED}❌ ngrok could not be found.${NC}"
    echo "Please install it from: https://ngrok.com/download"
    echo "After installation, don't forget to run: ngrok config add-authtoken <your-token>"
    exit 1
fi

echo -e "${PURPLE}📡 Tunneling backend (8000) to the world...${NC}"
echo "Use the URL provided by ngrok to update your Shopify App settings and 'APP_URL' in backend/.env"

ngrok http 8000
