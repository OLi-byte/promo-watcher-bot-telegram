#!/bin/bash
set -euo pipefail

SERVICE_NAME="telegram-bot"

SCRIPT_DIR=$(cd "$(dirname "$0")" && pwd)
cd "$SCRIPT_DIR/.."

echo "=== Instalando Docker e Docker Compose (Arch Linux) ==="
sudo pacman -Syu --noconfirm docker docker-compose-plugin

echo "=== Habilitando Docker ==="
sudo systemctl enable --now docker

echo "=== Adicionando usuário ao grupo docker ==="
if ! groups $USER | grep -q docker; then
    sudo usermod -aG docker "$USER"
    echo "⚠️ Faça logout/login para aplicar o grupo docker."
fi

echo "=== Buildando imagem ==="
docker compose build

# Obtém nome do volume diretamente do compose
SESSION_VOLUME=$(docker compose config --volumes | grep telegram-bot-session | awk '{print $2}')

echo "=== Verificando se o volume já possui sessão ==="
SESSION_FILES=$(docker run --rm -v "$SESSION_VOLUME":/data busybox sh -c "ls /data 2>/dev/null | wc -l")

if [ "$SESSION_FILES" -eq 0 ]; then
    echo "Primeira execução: rodando interativo para criar sessão..."
    docker compose run "$SERVICE_NAME"
else
    echo "Sessão existente. Iniciando em background..."
    docker compose up -d
fi
