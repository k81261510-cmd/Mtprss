#!/usr/bin/env bash
# Exit on error
set -o errexit

# Install Python requirements
pip install --no-cache-dir --upgrade -r requirements.txt

# Automatically download N_m3u8DL-RE for Linux if not already installed
if ! command -v N_m3u8DL-RE &> /dev/null; then
    echo "[Render Build] Downloading N_m3u8DL-RE for Linux x64..."
    mkdir -p /tmp/n_m3u8_install
    curl -sL "https://github.com/nilaoda/N_m3u8DL-RE/releases/download/v0.6.0-beta/N_m3u8DL-RE_v0.6.0-beta_linux-x64_20260629.tar.gz" -o /tmp/n_m3u8_install/n_m3u8.tar.gz
    tar -xzf /tmp/n_m3u8_install/n_m3u8.tar.gz -C /tmp/n_m3u8_install/
    mkdir -p bin
    mv /tmp/n_m3u8_install/N_m3u8DL-RE bin/N_m3u8DL-RE
    chmod +x bin/N_m3u8DL-RE
    rm -rf /tmp/n_m3u8_install
    echo "[Render Build] N_m3u8DL-RE installed to bin/N_m3u8DL-RE"
fi
