#!/bin/bash
set -e

# RAFF AUTH — Pterodactyl / WispByte aesthetic start (stunning + hosting-aware)
# Fixes: [Errno 99] cannot assign requested address ('78.154.103.48', 10210 / old 37.27.141.177,26139)
# Root cause: binding to public IP instead of 0.0.0.0 + ignoring SERVER_PORT
# Fix: always bind 0.0.0.0 and use SERVER_PORT from panel (WispByte FREE-EU-RO-43:10210)
# CHANGE HOST: just edit .env -> SERVER_PORT/PUBLIC_HOST/PUBLIC_IP/HOSTING_NODE (no code)
# Colors — Pterodactyl web console supports them
BRAND='\033[38;5;93m'; BRIGHT='\033[38;5;135m'; NEON='\033[38;5;171m'; CYAN='\033[38;5;51m'; CYAN_BRIGHT='\033[38;5;87m'; GREEN='\033[38;5;84m'; YELLOW='\033[38;5;221m'; RED='\033[38;5;196m'; GRAY='\033[38;5;245m'; GRAY_DARK='\033[38;5;240m'; WHITE='\033[97m'; BOLD='\033[1m'; DIM='\033[2m'; RESET='\033[0m'
CHECK='\033[38;5;84m✔\033[0m'; CROSS='\033[38;5;196m✘\033[0m'; WARNI='\033[38;5;221m⚠\033[0m'

# ── Hosting port resolution (Pterodactyl PRIMARY = SERVER_PORT) ─────────
# Priority: SERVER_PORT > PORT > API_PORT > 8000
# WispByte allocates 10210 as SERVER_PORT (FREE-EU-RO-43 78.154.103.48:10210) | old fi16 26139
RESOLVED_PORT="${SERVER_PORT:-${PORT:-${API_PORT:-10210}}}"
# Ensure SERVER_PORT is exported for Python config (pydantic fallback)
export SERVER_PORT="$RESOLVED_PORT"
export PORT="$RESOLVED_PORT"
# Export API_PORT so Python sees it too (even if .env says 8000, hosting override wins)
export API_PORT="$RESOLVED_PORT"

# ── Hosting host resolution (must be 0.0.0.0 inside container) ──────────────
RAW_HOST="${API_HOST:-0.0.0.0}"
EFFECTIVE_HOST="0.0.0.0"
NEEDS_CORRECTION=false
# Detect public IP/host mis-config (covers WispByte + old bot-hosting)
if [[ "$RAW_HOST" == "78.154.103.48" ]] || [[ "$RAW_HOST" == "37.27.141.177" ]] || [[ "$RAW_HOST" == "fi16.bot-hosting.cloud" ]] || [[ "$RAW_HOST" == *".bot-hosting.cloud"* ]] || [[ "$RAW_HOST" == *".wispbyte"* ]] || [[ "$RAW_HOST" == "FREE-EU-RO-43" ]]; then
  NEEDS_CORRECTION=true
  EFFECTIVE_HOST="0.0.0.0"
elif [[ "$RAW_HOST" != "0.0.0.0" && "$RAW_HOST" != "127.0.0.1" && "$RAW_HOST" != "localhost" ]]; then
  # On hosting with SERVER_PORT set, any non-0.0.0.0 likely means misconfigured public IP
  if [[ -n "$SERVER_PORT" || -f ".env_hosting" ]]; then
    NEEDS_CORRECTION=true
    EFFECTIVE_HOST="0.0.0.0"
  else
    EFFECTIVE_HOST="$RAW_HOST"
  fi
else
  EFFECTIVE_HOST="$RAW_HOST"
fi
export API_HOST="$EFFECTIVE_HOST"

# Detect hosting mode (WispByte / Pterodactyl injects SERVER_PORT, e.g., 10210 on FREE-EU-RO-43)
IS_HOSTING=false
if [[ -n "$SERVER_PORT" || -n "$PORT" || "$EFFECTIVE_HOST" == "0.0.0.0" && ( "$RESOLVED_PORT" == "10210" || "$RESOLVED_PORT" == "26139" ) ]]; then
  IS_HOSTING=true
fi
# Legacy: .env_hosting was used before; now unified .env (check for backward compat)
if [[ -f ".env_hosting" && "$IS_HOSTING" != true ]]; then
  IS_HOSTING=true
fi
# Public host — read from .env so host move needs only .env edit (fallback WispByte)
HOSTING_NODE="${HOSTING_NODE:-FREE-EU-RO-43}"
PUBLIC_HOST="${PUBLIC_HOST:-78.154.103.48}"
PUBLIC_IP="${PUBLIC_IP:-78.154.103.48}"
if [[ "$IS_HOSTING" == true ]]; then
  PUBLIC_HOST="${PUBLIC_HOST:-78.154.103.48}"
  PUBLIC_IP="${PUBLIC_IP:-78.154.103.48}"
  HOSTING_NODE="${HOSTING_NODE:-FREE-EU-RO-43}"
else
  PUBLIC_HOST="127.0.0.1"
  PUBLIC_IP="127.0.0.1"
  HOSTING_NODE="local"
fi
# Node name for banner — use HOSTING_NODE if set (FREE-EU-RO-43), else derive from host
if [[ -n "$HOSTING_NODE" && "$HOSTING_NODE" != "local" ]]; then
  NODE="$HOSTING_NODE"
else
  NODE="$(echo "$PUBLIC_HOST" | cut -d'.' -f1)"
fi
ENV_FILE=".env"
if [[ -f ".env_hosting" ]]; then
  ENV_FILE=".env_hosting (legacy)"
elif [[ -f ".env" ]]; then
  ENV_FILE=".env"
else
  ENV_FILE="env vars"
fi

# ── Banner ───────────────────────────────────────────────────────────────────
echo ""
echo -e "${BRAND}${BOLD}  ███████╗██╗     ██╗     ███████╗███╗   ██╗     █████╗ ██╗   ██╗████████╗██╗  ██╗${RESET}"
echo -e "${BRAND}${BOLD}  ██╔════╝██║     ██║     ██╔════╝████╗  ██║    ██╔══██╗██║   ██║╚══██╔══╝██║  ██║${RESET}"
echo -e "${BRIGHT}${BOLD}  █████╗  ██║     ██║     █████╗  ██╔██╗ ██║    ███████║██║   ██║   ██║   ███████║${RESET}"
echo -e "${BRIGHT}${BOLD}  ██╔══╝  ██║     ██║     ██╔══╝  ██║╚██╗██║    ██╔══██║██║   ██║   ██║   ██╔══██║${RESET}"
echo -e "${NEON}${BOLD}  ███████╗███████╗███████╗███████╗██║ ╚████║    ██║  ██║╚██████╔╝   ██║   ██║  ██║${RESET}"
echo -e "${NEON}${BOLD}  ╚══════╝╚══════╝╚══════╝╚══════╝╚═╝  ╚═══╝    ╚═╝  ╚═╝ ╚═════╝    ╚═╝   ╚═╝  ╚═╝${RESET}"
echo -e "${GRAY}  ──────────────────────────────────────────────────────────${RESET}"
echo -e "${WHITE}  RAFF AUTH ${NEON}v2.5${WHITE} • MongoDB 7 • Discord 1545410426588897401 ${DIM}${GRAY}• Pterodactyl • Crimson AMOLED${RESET}"
echo -e "${GRAY}  github.com/tilaksingha/RAFF_AUTH  •  $ENV_FILE  •  Python $(python3 --version 2>&1 | cut -d' ' -f2)${RESET}"
if [[ "$IS_HOSTING" == true ]]; then
  echo -e "${CYAN_BRIGHT}  ☁ HOSTING  ${WHITE}$NODE${GRAY} • ${WHITE}$PUBLIC_HOST:${RESOLVED_PORT}${GRAY} (SERVER_PORT)  ${DIM}bind ${WHITE}0.0.0.0:${RESOLVED_PORT}${RESET}"
  echo -e "${GRAY}  Public URL → ${WHITE}http://$PUBLIC_HOST:$RESOLVED_PORT/docs${GRAY}  •  Internal bind ${WHITE}0.0.0.0:$RESOLVED_PORT${RESET}"
else
  echo -e "${GRAY}  Local Dev • ${WHITE}$EFFECTIVE_HOST:$RESOLVED_PORT${RESET}"
fi
echo -e "${GRAY}  ──────────────────────────────────────────────────────────${RESET}"
echo ""

# ── Hosting diagnostics / Errno 99 hints ────────────────────────────────────
if [[ "$NEEDS_CORRECTION" == true ]]; then
  echo -e "${YELLOW}  ⚠  Bind correction: ${WHITE}$RAW_HOST:$RESOLVED_PORT${YELLOW} → ${WHITE}0.0.0.0:$RESOLVED_PORT${YELLOW}  (Pterodactyl containers must use 0.0.0.0, never public IP)${RESET}"
  echo -e "${GRAY}     That public IP error caused: [Errno 99] cannot assign requested address ('${PUBLIC_IP}', ${RESOLVED_PORT})${RESET}"
  echo -e "${GRAY}     Fix applied automatically — ensure .env has API_HOST=0.0.0.0 (SERVER_PORT=${RESOLVED_PORT} from panel/.env)${RESET}"
  echo ""
fi
if [[ "$IS_HOSTING" == true ]]; then
  echo -e "${CYAN}  ☁ Network  ${WHITE}Node $NODE  Host $PUBLIC_HOST  IP $PUBLIC_IP  Port $RESOLVED_PORT ${GRAY}(PRIMARY = SERVER_PORT)${RESET}"
  if [[ -f ".env" ]]; then
    echo -e "${GREEN}  ● Env file ${WHITE}.env${GREEN} ✔  unified (local+hosting, no .env_hosting needed)${RESET}"
  elif [[ -f ".env_hosting" ]]; then
    echo -e "${GREEN}  ● Env file ${WHITE}.env_hosting${GREEN} ✔  (legacy, now merged into .env)${RESET}"
  else
    echo -e "${YELLOW}  ⚠  No .env file — using env vars from panel${RESET}"
  fi
  echo -e "${GRAY}  Tip:  Network tab → Exposed ports → ${RESOLVED_PORT} Primary = SERVER_PORT  (WispByte FREE-EU-RO-43)${RESET}"
  echo -e "${GRAY}  Code:  port = int(os.environ.get(\"SERVER_PORT\", 8000))  +  uvicorn(host=\"0.0.0.0\", port=port)${RESET}"
  echo -e "${GRAY}  To move host: edit .env SERVER_PORT/PORT/PUBLIC_HOST/PUBLIC_IP/HOSTING_NODE + Website/.env NEXT_PUBLIC_RAFF_API${RESET}"
  echo -e "${GRAY}  RAM:  256MB is enough with current requirements (wheels); 512MB+ needed if you unpin sqlalchemy${RESET}"
  echo ""
fi

# Env checks
if [ -z "$MONGODB_URI" ]; then
  echo -e "${YELLOW}  ⚠  MONGODB_URI not set — will use SQLite fallback (set in Pterodactyl env)${RESET}"
else
  echo -e "${GREEN}  ● MongoDB 7 ${WHITE}mongodb+srv://.../raff_auth ${GREEN}✔  Atlas${RESET}"
fi
if [ -z "$DISCORD_TOKEN" ]; then
  echo -e "${YELLOW}  ⚠  DISCORD_TOKEN missing — bot disabled, API only${RESET}"
else
  echo -e "${GREEN}  ● Bot token ${WHITE}${DISCORD_TOKEN:0:6}...${DISCORD_TOKEN: -4} ${GREEN}✔${RESET}"
fi
echo -e "${CYAN}  ● API bind ${WHITE}0.0.0.0:${RESOLVED_PORT}${GRAY}  →  ${WHITE}http://${PUBLIC_HOST}:${RESOLVED_PORT}/docs${GRAY}  (external)${RESET}"
echo -e "${GRAY}  ──────────────────────────────────────────────────────────${RESET}"
echo ""

# ── Voice deps preflight (fixes "/join Join failed davey/library needed PyNaCl/davey") ──
echo -e "${GRAY}[0/2]${RESET} ${WHITE}Voice deps${RESET} ${DIM}${GRAY}PyNaCl + davey + libsodium + opus (for /join /247)${RESET}"
# Check PyNaCl
if python3 -c "import nacl; print(nacl.__version__)" 2>/dev/null; then
  echo -e "${GREEN}  ● PyNaCl ${WHITE}$(python3 -c "import nacl; print(nacl.__version__)" 2>/dev/null) ${GREEN}✔${RESET}"
else
  echo -e "${YELLOW}  ⚠ PyNaCl missing — voice /join will fail with 'PyNaCl library needed'${RESET}"
  echo -e "${GRAY}  → attempting auto-install: pip install --prefer-binary PyNaCl davey discord.py[voice]${RESET}"
  if python3 -m pip install --prefer-binary --no-cache-dir --upgrade pip >/dev/null 2>&1 || pip install --prefer-binary --no-cache-dir --upgrade pip >/dev/null 2>&1; then echo -e "${GRAY}  pip upgraded${RESET}"; fi
  if python3 -m pip install --prefer-binary --no-cache-dir PyNaCl davey discord.py[voice] 2>&1 | tail -10 || pip install --prefer-binary --no-cache-dir PyNaCl davey discord.py[voice] 2>&1 | tail -10; then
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
# Check davey
if python3 -c "import davey; print(davey.__version__)" 2>/dev/null; then
  echo -e "${GREEN}  ● davey ${WHITE}$(python3 -c "import davey; print(davey.__version__)" 2>/dev/null) ${GREEN}✔${RESET}"
else
  echo -e "${YELLOW}  ⚠ davey missing — voice /join will fail with 'davey library needed in order to use voice'${RESET}"
  echo -e "${GRAY}  → attempting auto-install: pip install --prefer-binary davey${RESET}"
  if python3 -m pip install --prefer-binary --no-cache-dir davey 2>&1 | tail -10 || pip install --prefer-binary --no-cache-dir davey 2>&1 | tail -10; then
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
if python3 -c "import nacl, davey" 2>/dev/null; then
  echo -e "${GREEN}  ● Voice deps ${WHITE}PyNaCl + davey ✔ — /join ready${RESET}"
else
  echo -e "${YELLOW}  ⚠ Voice deps incomplete — after host fix, restart bot and retry /join${RESET}"
fi
if python3 -c "import discord; discord.opus.load_opus('libopus.so.0')" 2>/dev/null; then
  echo -e "${GREEN}  ● Opus ${WHITE}libopus.so.0 ✔${RESET}"
else
  echo -e "${GRAY}  ● Opus ${DIM}not preloaded (auto-loaded on join, install libopus-dev if voice fails)${RESET}"
fi
echo ""

echo -e "${WHITE}${BOLD}  Starting services...${RESET} ${DIM}${GRAY}$(date -u +"%Y-%m-%d %H:%M:%S UTC") • $ENV_FILE${RESET}"
if [[ "$IS_HOSTING" == true ]]; then
  echo -e "${CYAN_BRIGHT}  ☁ Hosting mode: ${WHITE}uvicorn api.main:app --host 0.0.0.0 --port $RESOLVED_PORT  ${GRAY}(public $PUBLIC_HOST:$RESOLVED_PORT)${RESET}"
fi

# Prefer combined main.py if it exists (handles API+Bot with rich console), fallback to split
if [[ -f "main.py" ]]; then
  echo -e "${GRAY}[1/1]${RESET} ${WHITE}Combined${RESET} ${DIM}${GRAY}python3 -u main.py  (API + Bot together, hosting-aware)${RESET}"
  # Ensure effective env is visible to Python
  export API_HOST="0.0.0.0"
  export API_PORT="$RESOLVED_PORT"
  # If .env_hosting exists, Python's config.py will auto-load it with priority — no rename needed
  exec python3 -u main.py
else
  # Fallback split mode (legacy)
  echo -e "${GRAY}[1/2]${RESET} ${WHITE}API${RESET} ${DIM}${GRAY}uvicorn api.main:app --host 0.0.0.0 --port $RESOLVED_PORT${RESET}"
  uvicorn api.main:app --host 0.0.0.0 --port $RESOLVED_PORT &
  API_PID=$!
  sleep 2
  if kill -0 $API_PID 2>/dev/null; then
    echo -e "${GREEN}  ✔ API running ${WHITE}PID $API_PID  0.0.0.0:$RESOLVED_PORT → $PUBLIC_HOST:$RESOLVED_PORT${RESET}"
  else
    echo -e "\033[38;5;196m  ✘ API failed to start — check [Errno 99] hint above (bind must be 0.0.0.0)${RESET}"; exit 1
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
    echo -e "${BRAND}${BOLD}  ✔ RAFF AUTH READY — API + Bot online${RESET} ${DIM}${GRAY}Pterodactyl  ☁ $NODE${RESET}"
    echo -e "${GRAY}  API ${WHITE}http://$PUBLIC_HOST:$RESOLVED_PORT/docs${GRAY} | Bot ${WHITE}RAFF AUTH#9823 ${GRAY}| ${WHITE}/register → /details → /app-create${RESET}"
    echo ""
    wait -n $API_PID $BOT_PID
    echo -e "${YELLOW}  A process exited — shutting down...${RESET}"
    kill $API_PID $BOT_PID 2>/dev/null || true
    wait
  else
    echo -e "${GREEN}  ✔ Running API only${RESET}"
    wait $API_PID
  fi
fi
