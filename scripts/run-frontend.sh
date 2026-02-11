#!/bin/bash

# --- Color Definitions ---
GREEN='\033[0;32m'
BLUE='\033[0;34m'
NC='\033[0m'

echo -e "${BLUE}🚀 Preparing Frontend...${NC}"

# Get the script's directory
SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"
PROJECT_ROOT="$SCRIPT_DIR/.."
FRONTEND_DIR="$PROJECT_ROOT/frontend"

cd "$FRONTEND_DIR" || exit

# 1. Dependencies Check
# If node_modules is missing OR package.json is newer than node_modules, run install
if [ ! -d "node_modules" ] || [ "package.json" -nt "node_modules" ]; then
    echo -e "${BLUE}📦 Dependencies out of date. Installing...${NC}"
    npm install || npm install --legacy-peer-deps
else
    echo -e "${GREEN}✅ Dependencies up to date.${NC}"
fi

# 2. Start the App
echo -e "${BLUE}✨ Starting Astro Frontend...${NC}"
echo -e "${GREEN}🔗 Live at: http://localhost:4321${NC}"
npm run dev
