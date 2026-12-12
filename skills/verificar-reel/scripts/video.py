"""Prepara un vídeo para que Claude lo vea y lo oiga: descarga, metadatos,
fotogramas con su marca de tiempo y transcripción (subtítulos o Whisper local).

Uso (normalmente a través de preparar.py, que funciona en Windows, macOS y Linux):
    video.py <url-o-archivo> <carpeta-salida> [opciones]

Opciones:
    --modo verificar|ver     verificar (por defecto): pocos fotogramas, para leer texto en pantalla.
                             ver: muchos fotogramas según la duración, para entender lo que pasa.
    --inicio T / --fin T     centrarse en un tramo (SS, MM:SS o HH:MM:SS); más fotogramas por segundo
    --max-fotogramas N       tope de fotogramas (por defecto 15 en verificar, 100 en ver)
    --resolucion W           ancho de los fotogramas en px (por defecto 512; 1024 para letra pequeña)
    --modelo M               modelo de Whisper: tiny, base, small (por defecto), medium
    --idioma xx              idioma del audio (es, en...); por defecto se detecta
    --forzar-whisper         transcribir con Whisper aunque haya subtítulos
    --cookies ARCHIVO        cookies.txt (formato Netscape) para fuentes con login
    --cookies-from-browser B leer cookies de un navegador local (chrome, firefox, safari, edge, brave...)

Deja en <carpeta-salida>: video.mp4, video.info.json, metadatos.json, frames/NNN_tM-SS.jpg,
audio.wav (si hace falta Whisper) y transcripcion.txt.

Ideas de fotogramas por duración y subtítulos primero tomadas de /watch
(github.com/mathiaschu/watch, fork de bradautomates/claude-video, MIT).
"""
import argparse
import json
import re
import shutil
import subprocess
import sys
import time
import urllib.error
import urllib.request
import wave
from pathlib import Path

# La consola de Windows no siempre usa UTF-8: evitar errores con tildes y emojis
for _flujo in (sys.stdout, sys.stderr):
    try:
        _flujo.reconfigure(encoding="utf-8", errors="replace")
    except (AttributeError, ValueError):
        pass


def ruta_ffmpeg():
    """ffmpeg del sistema si existe; si no, el que trae imageio-ffmpeg (todas las plataformas)."""
    sistema = shutil.which("ffmpeg")
    if sistema:
        return sistema
    try:
        import imageio_ffmpeg
        return imageio_ffmpeg.get_ffmpeg_exe()
    except Exception:
        sys.exit("ERROR: no encuentro ffmpeg. Ejecuta preparar.py (instala uno propio) "
                 "o instala ffmpeg en el sistema.")


FFMPEG = ruta_ffmpeg()
TXT = {"text": True, "encoding": "utf-8", "errors": "replace"}

PATRON_IG = re.compile(r"instagram\.com/(?:[^/]+/)?(?:reel|reels|p|tv)/([A-Za-z0-9_-]+)")
EXT_VIDEO = {".mp4", ".mov", ".mkv", ".webm", ".m4v", ".avi"}
MAX_FPS = 2.0


def log(msg):
    print(f"[video] {msg}", file=sys.stderr, flush=True)


# ---------------------------------------------------------------- tiempo

def a_segundos(valor):
    if valor is None:
        return None
    partes = str(valor).strip().split(":")
    try:
        partes = [float(p) for p in partes]
    except ValueError:
        sys.exit(f"No entiendo el tiempo {valor!r} (usa SS, MM:SS o HH:MM:SS)")
    s = 0.0
    for p in partes:
        s = s * 60 + p
    return s


def fmt(seg, sep=":"):
    seg = int(round(seg))
    h, r = divmod(seg, 3600)
    m, s = divmod(r, 60)
    return f"{h}{sep}{m:02d}{sep}{s:02d}" if h else f"{m}{sep}{s:02d}"


# ---------------------------------------------------------------- descarga

def resolver_instagram(url):
    """Los enlaces /share/ redirigen al reel y luego al login: basta la primera redirección."""
    m = PATRON_IG.search(url)
    if m:
        return m.group(1)
    if "instagram.com/share/" not in url:
        return None
    destino = ""
    if shutil.which("curl"):
        try:
            cab = subprocess.run(["curl", "-sI", "-A", "Mozilla/5.0", url],
                                 capture_output=True, timeout=30, **TXT).stdout
            destino = next((l for l in cab.splitlines() if l.lower().startswith("location:")), "")
        except subprocess.TimeoutExpired:
            pass
    if not destino:
        class SinRedireccion(urllib.request.HTTPRedirectHandler):
            def redirect_request(self, *args, **kwargs):
                return None
        try:
            urllib.request.build_opener(SinRedireccion).open(
                urllib.request.Request(url, method="HEAD", headers={"User-Agent": "Mozilla/5.0"}),
                timeout=30)
        except urllib.error.HTTPError as e:
            destino = e.headers.get("Location", "")
        except Exception:
            pass
    m = PATRON_IG.search(destino)
    return m.group(1) if m else None


def args_cookies(a):
    if a.cookies:
        return ["--cookies", str(Path(a.cookies).expanduser().resolve())]
    if a.cookies_from_browser:
        return ["--cookies-from-browser", a.cookies_from_browser]
    return []


def descargar(url, salida, a):
    es_ig = "instagram.com" in url
    candidatas = [url]
    if es_ig:
        codigo = resolver_instagram(url)
        log(f"código de Instagram: {codigo or '(no detectado)'}")
        if codigo:
            candidatas = [f"https://www.instagram.com/reel/{codigo}/",
                          f"https://www.instagram.com/p/{codigo}/"]
    # Instagram limita las descargas anónimas: a veces la otra variante o un
    # reintento funciona. Con cookies o en otros sitios no merece la pena insistir.
    rondas = 3 if es_ig and not args_cookies(a) else 1
    ultimo = "?"
    for ronda in range(rondas):
        for u in candidatas:
            # Lista cerrada de idiomas: "es.*" también cogería traducciones automáticas
            # (es-en...). --ignore-errors: que un subtítulo bloqueado (429) no impida
            # descargar el vídeo.
            cmd = [sys.executable, "-m", "yt_dlp", "-q", "--no-warnings", "--no-playlist",
                   "--ignore-errors",
                   "-f", "bv*[height<=720]+ba/b[height<=720]/bv+ba/b",
                   "--merge-output-format", "mp4", "--write-info-json",
                   "--write-subs", "--write-auto-subs",
                   "--sub-langs", "es,es-ES,es-419,es-orig,en,en-US,en-GB,en-orig",
                   "--sub-format", "vtt/best", "--convert-subs", "vtt",
                   "--ffmpeg-location", FFMPEG, *args_cookies(a), "-o", str(salida / "video.%(ext)s"), "--", u]
            r = subprocess.run(cmd, capture_output=True, **TXT)
            # yt-dlp puede salir con error por un subtítulo aunque el vídeo esté bien
            if (salida / "video.mp4").exists():
                return True
            lineas = (r.stderr or r.stdout).strip().splitlines()
            ultimo = lineas[-1] if lineas else "?"
            log(f"intento fallido ({u}): {ultimo}")
        if ronda < rondas - 1:
            espera = 15 * (ronda + 1)
            log(f"reintentando en {espera} s...")
            time.sleep(espera)
    log(f"ERROR: no se pudo descargar. Último error: {ultimo}")
    bajo = ultimo.lower()
    if any(k in bajo for k in ("login", "rate-limit", "private", "403", "sign in", "cookies")):
        print("NECESITA_LOGIN: la fuente pide iniciar sesión, está limitando las descargas o bloquea este servidor.")
    return False


# ---------------------------------------------------------------- metadatos

def sondear(video):
    """Duración y pistas con PyAV (instalado con faster-whisper): así no hace falta ffprobe."""
    import av
    with av.open(str(video)) as c:
        dur = c.duration / 1_000_000 if c.duration else 0.0
        if not dur:
            dur = max((float(s.duration * s.time_base) for s in c.streams if s.duration), default=0.0)
        v = c.streams.video[0] if c.streams.video else None
        return {
            "duracion": float(dur),
            "tiene_audio": bool(c.streams.audio),
            "ancho": v.codec_context.width if v else None,
            "alto": v.codec_context.height if v else None,
        }


def metadatos(salida, sonda, origen):
    ruta = salida / "video.info.json"
    info = json.loads(ruta.read_text(encoding="utf-8")) if ruta.exists() else {}
    fecha = info.get("upload_date") or ""
    if len(fecha) == 8:
        fecha = f"{fecha[:4]}-{fecha[4:6]}-{fecha[6:]}"
    datos = {
        "titulo": info.get("title"),
        "autor": info.get("uploader") or info.get("channel"),
        "cuenta": info.get("channel") or info.get("uploader_id"),
        "descripcion": info.get("description"),
        "fecha": fecha or None,
        "vistas": info.get("view_count"),
        "likes": info.get("like_count"),
        "comentarios": info.get("comment_count"),
        "duracion_s": round(sonda["duracion"], 1),
        "url": info.get("webpage_url") or origen,
    }
    datos = {k: v for k, v in datos.items() if v not in (None, "")}
    (salida / "metadatos.json").write_text(json.dumps(datos, ensure_ascii=False, indent=2),
                                           encoding="utf-8")
    return datos


# ---------------------------------------------------------------- fotogramas

def presupuesto(dur, modo, enfocado, max_fotogramas):
    """Devuelve (fps, n). Más fotogramas en vídeos cortos y tramos concretos,
    porque el coste en tokens crece con cada imagen."""
    if dur <= 0:
        return 1.0, 1
    if modo == "verificar" and not enfocado:
        tope = max_fotogramas or 15
        n = min(tope, max(4, int(dur // 5) + 1))  # ~1 cada 5 s
    elif enfocado:
        tope = max_fotogramas or 100
        n = min(tope, 10 if dur <= 5 else 30 if dur <= 15 else 60 if dur <= 30 else 80 if dur <= 60 else 100)
    else:
        tope = max_fotogramas or 100
        n = min(tope, max(12, int(round(dur))) if dur <= 30 else 40 if dur <= 60
                else 60 if dur <= 180 else 80 if dur <= 600 else 100)
    fps = min(MAX_FPS, n / dur)
    return fps, max(1, min(n, int(round(fps * dur)) or 1))


def fotogramas(video, salida, ini, fin, fps, n, ancho):
    carpeta = salida / "frames"
    if carpeta.exists():
        shutil.rmtree(carpeta)
    carpeta.mkdir()
    rango = (["-ss", str(ini)] if ini else []) + (["-to", str(fin)] if fin else [])
    subprocess.run([FFMPEG, "-loglevel", "error", "-y", *rango, "-i", str(video),
                    "-vf", f"fps={fps:.4f},scale={ancho}:-2", "-frames:v", str(n), "-q:v", "4",
                    str(carpeta / "tmp_%04d.jpg")], check=True)
    rutas = []
    for i, f in enumerate(sorted(carpeta.glob("tmp_*.jpg"))):
        t = (ini or 0) + i / fps
        # número de orden delante para que se listen bien; décimas si hay >1 por segundo
        destino = carpeta / f"{i + 1:03d}_t{fmt_fino(t, fps, '-')}.jpg"
        f.rename(destino)
        rutas.append((t, destino))
    return rutas


def fmt_fino(seg, fps, sep=":"):
    if fps <= 1:
        return fmt(seg, sep)
    m, s = divmod(seg, 60)
    return f"{int(m)}{sep}{s:04.1f}"


# ---------------------------------------------------------------- transcripción

ETIQUETA = re.compile(r"<[^>]+>")
TIEMPO_VTT = re.compile(r"(\d+):(\d\d):(\d\d)[.,](\d+)\s+-->|(\d+):(\d\d)[.,](\d+)\s+-->")


def leer_vtt(ruta):
    """Subtítulos VTT → [(seg, texto)], quitando las repeticiones en cascada
    típicas de los subtítulos automáticos de YouTube."""
    segs, t, buffer = [], None, []

    def volcar():
        if t is not None and buffer:
            txt = " ".join(buffer).strip()
            if txt and (not segs or txt != segs[-1][1]):
                segs.append((t, txt))

    for linea in ruta.read_text(encoding="utf-8", errors="ignore").splitlines():
        m = TIEMPO_VTT.search(linea)
        if m:
            volcar()
            buffer = []
            if m.group(1):
                t = int(m.group(1)) * 3600 + int(m.group(2)) * 60 + int(m.group(3))
            else:
                t = int(m.group(5)) * 60 + int(m.group(6))
            continue
        limpio = ETIQUETA.sub("", linea).strip()
        if limpio and t is not None and not limpio.isdigit() and limpio not in buffer:
            buffer.append(limpio)
    volcar()
    # Cada bloque de los subtítulos automáticos repite el final del anterior:
    # quedarse solo con las palabras nuevas (solapamiento final/inicio más largo).
    limpio, previas = [], []
    for t, txt in segs:
        palabras = txt.split()
        solape = 0
        for k in range(min(len(previas), len(palabras)), 0, -1):
            if previas[-k:] == palabras[:k]:
                solape = k
                break
        nuevas = palabras[solape:]
        previas = palabras
        if nuevas:
            limpio.append((t, " ".join(nuevas)))
    return limpio


def elegir_subtitulo(salida):
    subs = sorted(salida.glob("video*.vtt"))
    # preferir subtítulos manuales en español, luego español, luego inglés
    for pref in (".es.vtt", ".es-ES.", ".es-419.", ".es-orig.", ".en.vtt", ".en-"):
        for s in subs:
            if pref in s.name:
                return s
    return subs[0] if subs else None


def whisper(video, salida, ini, fin, modelo, idioma):
    import numpy as np
    from faster_whisper import WhisperModel

    rango = (["-ss", str(ini)] if ini else []) + (["-to", str(fin)] if fin else [])
    wav = salida / "audio.wav"
    subprocess.run([FFMPEG, "-loglevel", "error", "-y", *rango, "-i", str(video),
                    "-vn", "-ar", "16000", "-ac", "1", str(wav)], check=True)
    # Audio ya decodificado: algunas versiones de PyAV fallan dentro de faster-whisper
    with wave.open(str(wav)) as w:
        audio = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32) / 32768
    m = WhisperModel(modelo, device="cpu", compute_type="int8")
    segs, info = m.transcribe(audio, language=idioma, beam_size=5, vad_filter=True)
    return [((ini or 0) + s.start, s.text.strip()) for s in segs], info.language


# ---------------------------------------------------------------- principal

def main():
    p = argparse.ArgumentParser()
    p.add_argument("origen")
    p.add_argument("salida")
    p.add_argument("--modo", choices=["verificar", "ver"], default="verificar")
    p.add_argument("--inicio")
    p.add_argument("--fin")
    p.add_argument("--max-fotogramas", type=int)
    p.add_argument("--resolucion", type=int, default=512)
    p.add_argument("--modelo", default="small")
    p.add_argument("--idioma")
    p.add_argument("--forzar-whisper", action="store_true")
    p.add_argument("--cookies")
    p.add_argument("--cookies-from-browser")
    a = p.parse_args()

    salida = Path(a.salida).expanduser()
    salida.mkdir(parents=True, exist_ok=True)
    video = salida / "video.mp4"
    local = Path(a.origen).expanduser()

    if video.exists():
        log("video.mp4 ya existe en la carpeta; se reutiliza")
    elif local.is_file() and local.suffix.lower() in EXT_VIDEO:
        video = local.resolve()
        log(f"archivo local: {video}")
    elif not descargar(a.origen, salida, a):
        sys.exit(1)

    sonda = sondear(video)
    datos = metadatos(salida, sonda, a.origen)
    print("=== METADATOS ===")
    print(json.dumps(datos, ensure_ascii=False, indent=2))

    ini, fin = a_segundos(a.inicio), a_segundos(a.fin)
    dur_total = sonda["duracion"]
    fin_efectivo = min(fin, dur_total) if fin else dur_total
    tramo = max(0.0, fin_efectivo - (ini or 0))
    enfocado = ini is not None or fin is not None
    if not enfocado and dur_total > 600:
        print(f"\nAVISO: el vídeo dura {fmt(dur_total)}; los fotogramas quedarán muy espaciados. "
              "Mejor centrarse en un tramo con --inicio/--fin.")

    fps, n = presupuesto(tramo, a.modo, enfocado, a.max_fotogramas)
    rutas = fotogramas(video, salida, ini, fin, fps, n, a.resolucion)
    print(f"\n=== FOTOGRAMAS ({len(rutas)}, {fps:.2f} fps, {a.resolucion}px) ===")
    for t, r in rutas:
        print(f"t={fmt_fino(t, fps)}  {r}")

    segmentos, fuente = [], None
    sub = None if a.forzar_whisper else elegir_subtitulo(salida)
    if sub:
        segmentos = [(t, x) for t, x in leer_vtt(sub)
                     if (ini is None or t >= ini) and (fin is None or t <= fin)]
        fuente = f"subtítulos ({sub.name})"
    if not segmentos and sonda["tiene_audio"]:
        log(f"transcribiendo con Whisper '{a.modelo}' (1-2 min la primera vez)...")
        segmentos, idioma = whisper(video, salida, ini, fin, a.modelo, a.idioma)
        fuente = f"Whisper local '{a.modelo}', idioma {idioma}"

    texto = "\n".join(f"[{fmt(t)}] {x}" for t, x in segmentos)
    (salida / "transcripcion.txt").write_text(f"# fuente: {fuente}\n{texto}\n", encoding="utf-8")
    print(f"\n=== TRANSCRIPCIÓN ({fuente or 'sin audio'}) ===")
    if texto:
        print(texto)
    elif not sonda["tiene_audio"]:
        print("(el vídeo no tiene audio: usa los fotogramas y la descripción)")
    else:
        print("(no se detectó voz: puede ser solo música; usa los fotogramas)")
    print(f"\nCarpeta de trabajo: {salida}")


if __name__ == "__main__":
    main()
