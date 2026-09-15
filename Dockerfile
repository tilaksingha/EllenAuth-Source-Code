FROM python:3.12-slim

WORKDIR /app

# System deps — voice needs libsodium (PyNaCl) + opus + ffmpeg + build tools
RUN apt-get update && apt-get install -y --no-install-recommends \
    gcc \
    libffi-dev \
    libsodium-dev \
    libopus-dev \
    libopus0 \
    opus-tools \
    ffmpeg \
    python3-dev \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .
RUN pip install --no-cache-dir --upgrade pip && \
    pip install --prefer-binary --no-cache-dir -r requirements.txt && \
    python3 -c "import nacl; print(f'PyNaCl {nacl.__version__} OK')" || (echo "PyNaCl missing — retry" && pip install --prefer-binary --no-cache-dir PyNaCl davey && python3 -c "import nacl; print('PyNaCl retry OK')") && \
    python3 -c "import davey; print(f'davey {davey.__version__} OK')" || (echo "davey missing — retry" && pip install --prefer-binary --no-cache-dir davey && python3 -c "import davey; print('davey retry OK')") && \
    python3 -c "import nacl, davey; print('Voice deps OK: PyNaCl + davey')"

COPY . .

# Pterodactyl expects port 8000
EXPOSE 8000

# Start both API and Bot; if DISCORD_TOKEN missing, only API runs
CMD ["bash", "pterodactyl/start.sh"]
