FROM python:3.11-slim

RUN apt-get update -y && apt-get upgrade -y \
    && apt-get install -y --no-install-recommends \
       gcc libffi-dev musl-dev ffmpeg aria2 python3-pip curl wget tar ca-certificates \
    && apt-get clean \
    && rm -rf /var/lib/apt/lists/*

# Automatically download & install N_m3u8DL-RE Linux binary on Render
RUN wget -qO /tmp/n_m3u8.tar.gz "https://github.com/nilaoda/N_m3u8DL-RE/releases/download/v0.6.0-beta/N_m3u8DL-RE_v0.6.0-beta_linux-x64_20260629.tar.gz" \
    && tar -xzf /tmp/n_m3u8.tar.gz -C /tmp/ \
    && mv /tmp/N_m3u8DL-RE /usr/local/bin/N_m3u8DL-RE \
    && chmod +x /usr/local/bin/N_m3u8DL-RE \
    && rm -rf /tmp/n_m3u8*

COPY . /app/
WORKDIR /app/
RUN pip3 install --no-cache-dir --upgrade --requirement requirements.txt
CMD python3 modules/main.py

