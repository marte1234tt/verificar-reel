#!/usr/bin/env python3
"""Lanzador multiplataforma (Windows, macOS, Linux) de verificar-reel.

La primera vez crea un entorno aislado con yt-dlp, faster-whisper e
imageio-ffmpeg (que trae su propio ffmpeg, así que no hay que instalarlo
aparte) y después ejecuta video.py con los argumentos recibidos.

Uso:
    python3 preparar.py <url-o-archivo> <carpeta-salida> [opciones de video.py]
    python3 preparar.py --comprobar     solo prepara el entorno y sale
    python3 preparar.py --actualizar ...  actualiza yt-dlp antes (si Instagram/TikTok
                                          cambian y la descarga deja de funcionar)
En Windows usa `python` o `py` en lugar de `python3`.
"""
import os
import subprocess
import sys
import venv
from pathlib import Path

DIR = Path(__file__).resolve().parent
PAQUETES = ["yt-dlp", "faster-whisper", "numpy", "imageio-ffmpeg"]
ES_WINDOWS = os.name == "nt"


def ruta_venv():
    propia = os.environ.get("VERIFICAR_REEL_VENV")
    if propia:
        return Path(propia).expanduser()
    if ES_WINDOWS and os.environ.get("LOCALAPPDATA"):
        return Path(os.environ["LOCALAPPDATA"]) / "verificar-reel" / "venv"
    return Path.home() / ".cache" / "verificar-reel" / "venv"


def python_de(v):
    return v / ("Scripts/python.exe" if ES_WINDOWS else "bin/python")


def listo(py):
    if not py.exists():
        return False
    r = subprocess.run([str(py), "-c", "import yt_dlp, faster_whisper, imageio_ffmpeg, av"],
                       capture_output=True)
    return r.returncode == 0


def pip(py, *args):
    subprocess.run([str(py), "-m", "pip", "install", "-q", "--disable-pip-version-check", *args],
                   check=True, stdout=sys.stderr)


def preparar(actualizar=False):
    if sys.version_info < (3, 9):
        sys.exit(f"ERROR: hace falta Python 3.9 o superior (tienes {sys.version.split()[0]}).")
    v = ruta_venv()
    py = python_de(v)
    if not listo(py):
        print(f"[preparar] Creando entorno en {v} (solo la primera vez, 1-2 min)...", file=sys.stderr)
        try:
            venv.create(v, with_pip=True, clear=py.exists())
        except Exception as e:  # p. ej. Debian/Ubuntu sin el paquete python3-venv
            sys.exit(f"ERROR: no se pudo crear el entorno ({e}).\n"
                     "En Debian/Ubuntu instala antes: sudo apt install python3-venv")
        pip(py, "--upgrade", "pip")
        pip(py, *PAQUETES)
    elif actualizar:
        print("[preparar] Actualizando yt-dlp...", file=sys.stderr)
        pip(py, "--upgrade", "yt-dlp")
    return py


def main():
    args = sys.argv[1:]
    actualizar = "--actualizar" in args
    args = [a for a in args if a != "--actualizar"]
    py = preparar(actualizar)
    if args == ["--comprobar"]:
        print(f"OK: entorno listo en {py.parent.parent}")
        return
    # -I: no cargar módulos de la carpeta actual (los vídeos descargados son datos no fiables)
    r = subprocess.run([str(py), "-I", str(DIR / "video.py"), *args])
    sys.exit(r.returncode)


if __name__ == "__main__":
    main()
