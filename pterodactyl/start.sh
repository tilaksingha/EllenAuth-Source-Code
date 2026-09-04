#!/bin/bash
set -e

echo "[RAFF AUTH] Starting..."

# Wait for DB init is handled by app lifespan

# Start API in background
echo "[RAFF AUTH] Starting API on $API_HOST:$API_PORT"
uvicorn api.main:app --host ${API_HOST:-0.0.0.0} --port ${API_PORT:-8000} &
API_PID=$!

# Start Bot if token present
if [ -n "$DISCORD_TOKEN" ]; then
  echo "[RAFF AUTH] Starting Discord Bot..."
  python -m bot.main &
  BOT_PID=$!
  echo "[RAFF AUTH] API PID $API_PID | Bot PID $BOT_PID"
  # Wait for either to exit
  wait -n $API_PID $BOT_PID
  echo "[RAFF AUTH] A process exited, shutting down..."
  kill $API_PID $BOT_PID 2>/dev/null || true
  wait
else
  echo "[RAFF AUTH] DISCORD_TOKEN not set - running API only"
  wait $API_PID
fi
