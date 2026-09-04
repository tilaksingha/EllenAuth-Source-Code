#!/bin/bash
set -e

# RAFF AUTH — Pterodactyl aesthetic start
# Colors (ANSI) — Pterodactyl web console supports them
BRAND='\033[38;5;93m'; BRIGHT='\033[38;5;135m'; NEON='\033[38;5;171m'; CYAN='\033[38;5;51m'; GREEN='\033[38;5;84m'; YELLOW='\033[38;5;221m'; GRAY='\033[38;5;245m'; WHITE='\033[97m'; BOLD='\033[1m'; DIM='\033[2m'; RESET='\033[0m'

echo -e "${BRAND}${BOLD}  ██████╗  █████╗ ███████╗███████╗    █████╗ ██╗   ██╗████████╗██╗  ██╗${RESET}"
echo -e "${BRAND}${BOLD}  ██╔══██╗██╔══██╗██╔════╝██╔════╝   ██╔══██╗██║   ██║╚══██╔══╝██║  ██║${RESET}"
echo -e "${BRIGHT}${BOLD}  ██████╔╝███████║█████╗  █████╗     ███████║██║   ██║   ██║   ███████║${RESET}"
echo -e "${BRIGHT}${BOLD}  ██╔══██╗██╔══██║██╔══╝  ██╔══╝     ██╔══██║██║   ██║   ██║   ██╔══██║${RESET}"
echo -e "${NEON}${BOLD}  ██║  ██║██║  ██║██║     ██║        ██║  ██║╚██████╔╝   ██║   ██║  ██║${RESET}"
echo -e "${GRAY}  ──────────────────────────────────────────────────────────${RESET}"
echo -e "${WHITE}  RAFF AUTH ${NEON}v2.2${WHITE} • MongoDB 7 • Discord 1545410426588897401 ${DIM}${GRAY}• Pterodactyl${RESET}"
echo -e "${GRAY}  github.com/tilaksingha/RAFF_AUTH${RESET}"
echo ""

if [ -z "$MONGODB_URI" ]; then
  echo -e "${YELLOW}  ⚠  MONGODB_URI not set — will use SQLite fallback (set in Pterodactyl env)${RESET}"
else
  echo -e "${GREEN}  ● MongoDB 7 ${WHITE}mongodb+srv://.../raff_auth ${GREEN}✔${RESET}"
fi
if [ -z "$DISCORD_TOKEN" ]; then
  echo -e "${YELLOW}  ⚠  DISCORD_TOKEN missing — bot disabled, API only${RESET}"
else
  echo -e "${GREEN}  ● Bot token ${WHITE}${DISCORD_TOKEN:0:6}... ${GREEN}✔${RESET}"
fi
echo -e "${CYAN}  ● API ${WHITE}${API_HOST:-0.0.0.0}:${API_PORT:-8000} ${GRAY}docs /docs${RESET}"
echo -e "${GRAY}  ──────────────────────────────────────────────────────────${RESET}"
echo ""

echo -e "${WHITE}${BOLD}  Starting services...${RESET}"

echo -e "${GRAY}[1/2]${RESET} ${WHITE}API${RESET} ${DIM}${GRAY}uvicorn api.main:app --host ${API_HOST:-0.0.0.0} --port ${API_PORT:-8000}${RESET}"
uvicorn api.main:app --host ${API_HOST:-0.0.0.0} --port ${API_PORT:-8000} &
API_PID=$!
sleep 2
if kill -0 $API_PID 2>/dev/null; then
  echo -e "${GREEN}  ✔ API running ${WHITE}PID $API_PID${RESET}"
else
  echo -e "\033[38;5;196m  ✘ API failed to start${RESET}"; exit 1
fi

if [ -n "$DISCORD_TOKEN" ]; then
  echo -e "${GRAY}[2/2]${RESET} ${WHITE}Bot${RESET} ${DIM}${GRAY}python -m bot.main${RESET}"
  python -m bot.main &
  BOT_PID=$!
  sleep 3
  if kill -0 $BOT_PID 2>/dev/null; then
    echo -e "${GREEN}  ✔ Bot running ${WHITE}PID $BOT_PID${RESET}"
  else
    echo -e "${YELLOW}  ⚠ Bot exited quickly — check logs${RESET}"
  fi
  echo ""
  echo -e "${BRAND}${BOLD}  ✔ RAFF AUTH READY — API + Bot online${RESET} ${DIM}${GRAY}Pterodactyl${RESET}"
  echo -e "${GRAY}  API ${WHITE}${API_HOST:-0.0.0.0}:${API_PORT:-8000} ${GRAY}| Bot ${WHITE}RAFF AUTH#9823 ${GRAY}| ${WHITE}/register → /details → /app-create${RESET}"
  echo ""
  wait -n $API_PID $BOT_PID
  echo -e "${YELLOW}  A process exited — shutting down...${RESET}"
  kill $API_PID $BOT_PID 2>/dev/null || true
  wait
else
  echo -e "${GREEN}  ✔ Running API only${RESET}"
  wait $API_PID
fi
