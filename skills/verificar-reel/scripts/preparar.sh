#!/usr/bin/env bash
# Prepara un entorno Python aislado con yt-dlp y faster-whisper (solo la primera vez)
# y ejecuta video.py con los argumentos recibidos.
# Uso: preparar.sh <url-o-archivo> <carpeta-salida> [opciones de video.py]
set -euo pipefail

DIR_SCRIPT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
VENV="${VERIFICAR_REEL_VENV:-$HOME/.cache/verificar-reel/venv}"

if ! command -v ffmpeg >/dev/null 2>&1; then
  echo "ERROR: falta ffmpeg. Instálalo (apt-get install -y ffmpeg / brew install ffmpeg)." >&2
  exit 2
fi

if [ ! -x "$VENV/bin/python" ] || ! "$VENV/bin/python" -c "import yt_dlp, faster_whisper" 2>/dev/null; then
  echo "[preparar] Creando entorno en $VENV (solo la primera vez)..." >&2
  python3 -m venv "$VENV"
  "$VENV/bin/pip" install -q --disable-pip-version-check yt-dlp faster-whisper numpy >&2
fi

# -I: no cargar módulos de la carpeta actual (los vídeos descargados son datos no fiables)
exec "$VENV/bin/python" -I "$DIR_SCRIPT/video.py" "$@"
