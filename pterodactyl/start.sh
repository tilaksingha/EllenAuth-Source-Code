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

# --- Voice deps preflight (fixes "/join Join failed davey/library needed PyNaCl/davey") ---
echo -e "${GRAY}[0/2]${RESET} ${WHITE}Voice deps${RESET} ${DIM}${GRAY}PyNaCl + davey + libsodium + opus (for /join /247)${RESET}"
# Check PyNaCl
if python3 -c "import nacl; print(nacl.__version__)" 2>/dev/null; then
  echo -e "${GREEN}  ● PyNaCl ${WHITE}$(python3 -c "import nacl; print(nacl.__version__)" 2>/dev/null) ${GREEN}✔${RESET}"
else
  echo -e "${YELLOW}  ⚠ PyNaCl missing — voice /join will fail with 'PyNaCl library needed'${RESET}"
  echo -e "${GRAY}  → attempting auto-install: pip install PyNaCl davey discord.py[voice]${RESET}"
  if python3 -m pip install --no-cache-dir --upgrade pip >/dev/null 2>&1 || pip install --no-cache-dir --upgrade pip >/dev/null 2>&1; then echo -e "${GRAY}  pip upgraded${RESET}"; fi
  if python3 -m pip install --no-cache-dir PyNaCl davey discord.py[voice] 2>&1 | tail -8 || pip install --no-cache-dir PyNaCl davey discord.py[voice] 2>&1 | tail -8; then
    if python3 -c "import nacl" 2>/dev/null; then
      echo -e "${GREEN}  ● PyNaCl auto-installed ✔ — /join should now work${RESET}"
    else
      echo -e "\033[38;5;196m  ✘ PyNaCl still missing after pip — apt libsodium/opus may be missing${RESET}"
      echo -e "${GRAY}  Host fix: apt update && apt install -y libsodium-dev libopus-dev ffmpeg libffi-dev gcc python3-dev && pip install -r requirements.txt${RESET}"
    fi
  else
    echo -e "${YELLOW}  pip auto-install failed — run manually: pip install -r requirements.txt${RESET}"
  fi
fi
# Check davey (new in discord.py 2.7 — required for voice, error "davey library needed")
if python3 -c "import davey; print(davey.__version__)" 2>/dev/null; then
  echo -e "${GREEN}  ● davey ${WHITE}$(python3 -c "import davey; print(davey.__version__)" 2>/dev/null) ${GREEN}✔${RESET}"
else
  echo -e "${YELLOW}  ⚠ davey missing — voice /join will fail with 'davey library needed in order to use voice'${RESET}"
  echo -e "${GRAY}  → attempting auto-install: pip install davey${RESET}"
  if python3 -m pip install --no-cache-dir davey 2>&1 | tail -8 || pip install --no-cache-dir davey 2>&1 | tail -8; then
    if python3 -c "import davey" 2>/dev/null; then
      echo -e "${GREEN}  ● davey auto-installed ✔ — /join should now work${RESET}"
    else
      echo -e "\033[38;5;196m  ✘ davey still missing after pip — check pip logs above${RESET}"
      echo -e "${GRAY}  Host fix: pip install -r requirements.txt (contains davey>=0.1.0) or pip install davey${RESET}"
    fi
  else
    echo -e "${YELLOW}  pip install davey failed — run manually: pip install davey${RESET}"
  fi
fi
# Final combined check
if python3 -c "import nacl, davey" 2>/dev/null; then
  echo -e "${GREEN}  ● Voice deps ${WHITE}PyNaCl + davey ✔ — /join ready${RESET}"
else
  echo -e "${YELLOW}  ⚠ Voice deps incomplete — after host fix, restart bot and retry /join${RESET}"
fi
# Opus check (non-blocking — join needs PyNaCl+davey, opus for audio)
if python3 -c "import discord; discord.opus.load_opus('libopus.so.0')" 2>/dev/null; then
  echo -e "${GREEN}  ● Opus ${WHITE}libopus.so.0 ✔${RESET}"
else
  echo -e "${GRAY}  ● Opus ${DIM}not preloaded (auto-loaded on join, install libopus-dev if voice fails)${RESET}"
fi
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
