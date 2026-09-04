FROM python:3.12-slim

WORKDIR /app

# System deps
RUN apt-get update && apt-get install -y --no-install-recommends \
    gcc \
    libffi-dev \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

# Pterodactyl expects port 8000
EXPOSE 8000

# Start both API and Bot; if DISCORD_TOKEN missing, only API runs
CMD ["bash", "pterodactyl/start.sh"]
