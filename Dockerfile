# Dockerfile
FROM python:3.11-slim

WORKDIR /app

# Install system deps (kept minimal)
RUN apt-get update \
 && apt-get install -y --no-install-recommends build-essential \
 && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy app
COPY . .

ENV PYTHONUNBUFFERED=1
ENV TZ=UTC

# Make sure bot uses the DB at /data/metagame_enhanced.db
# (your code already uses relative path; prefer absolute path in env)
ENV DB_PATH=/data/metagame_enhanced.db

CMD ["python", "ultimate_bot.py"]
