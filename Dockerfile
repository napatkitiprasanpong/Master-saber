# Hosts the game + YouTube download helper in public mode (any device, link only).
# Build:  docker build -t master-saber .
# Run:    docker run -p 8000:8000 -e MS_ORIGINS=https://YOURNAME.github.io master-saber
FROM python:3.12-slim
RUN apt-get update && apt-get install -y --no-install-recommends ffmpeg nodejs ca-certificates \
    && rm -rf /var/lib/apt/lists/*
WORKDIR /app
RUN pip install --no-cache-dir "yt-dlp[default]"
COPY . .
ENV MS_PUBLIC=1 PORT=8000
EXPOSE 8000
CMD ["python", "server.py", "--public"]
