#!/bin/bash

# --- Color Definitions ---
CYAN='\033[0;36m'
GREEN='\033[0;32m'
NC='\033[0m'

echo -e "${CYAN}===================================${NC}"
echo -e "${CYAN}   Shopify Headless Boilerplate    ${NC}"
echo -e "${CYAN}===================================${NC}"

# Get absolute path to the project root
PROJECT_ROOT="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"

# Ensure scripts are executable
chmod +x "$PROJECT_ROOT/scripts/"*.sh

print_menu() {
    echo -e "\nWhat would you like to do?"
    echo "1) 🚀 Start All (Backend, Frontend, Ngrok in separate tabs)"
    echo "2) 🔥 Run Backend"
    echo "3) ✨ Run Frontend"
    echo "4) 🌐 Run Ngrok"
    echo "q) Quit"
    echo -n "Select an option: "
}

run_all() {
    echo -e "${GREEN}Opening services in new Terminal tabs...${NC}"
    
    # Run Backend
    osascript -e "tell application \"Terminal\" to do script \"cd '$PROJECT_ROOT' && ./scripts/run-backend.sh\""
    
    # Run Frontend
    osascript -e "tell application \"Terminal\" to do script \"cd '$PROJECT_ROOT' && ./scripts/run-frontend.sh\""
    
    # Run Ngrok
    osascript -e "tell application \"Terminal\" to do script \"cd '$PROJECT_ROOT' && ./scripts/run-ngrok.sh\""

    echo -e "\n${CYAN}✨ Full Stack is launching!${NC}"
    echo -e "-----------------------------------"
    echo -e "🎨 Frontend: ${GREEN}http://localhost:4321${NC}"
    echo -e "⚙️  Backend:  ${GREEN}http://localhost:8000${NC}"
    echo -e "🌐 Ngrok:    Check the third tab for your public URL"
    echo -e "-----------------------------------"
    echo -e "${YELLOW}Note: Check the backend tab to ensure your .env is configured!${NC}"
    
    echo -e "\nPress any key to return to menu or 'q' to exit..."
    read -n 1 -r key
    if [[ $key == "q" ]]; then exit 0; fi
}

while true; do
    print_menu
    read -r opt
    case $opt in
        1) run_all ;;
        2) "$PROJECT_ROOT/scripts/run-backend.sh" ;;
        3) "$PROJECT_ROOT/scripts/run-frontend.sh" ;;
        4) "$PROJECT_ROOT/scripts/run-ngrok.sh" ;;
        q) exit 0 ;;
        *) echo "Invalid option" ;;
    esac
done
