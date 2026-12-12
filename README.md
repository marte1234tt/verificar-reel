# verificar-reel

**Una skill para Claude que ve, transcribe y verifica vídeos de redes sociales.** Pega un reel de Instagram, un TikTok o un vídeo de YouTube y pregunta *"¿esto es verdad?"*: Claude descarga el vídeo, lo transcribe en tu máquina con Whisper, comprueba cada afirmación con fuentes y te devuelve una tabla de veredictos.

[English version](README.en.md)

```
tú:     https://www.instagram.com/share/XXXX ¿es verdad esto?
Claude: Exagerado: el modelo existe, pero lo de "acaba de matar a Claude Code" es falso.
        Transcripción · tabla ✅ / 🟡 / ❌ · fuentes
```

## Qué hace

Tiene dos modos y Claude elige uno según tu pregunta:

| Modo | Cuándo | Qué hace |
|---|---|---|
| **Verificar** (por defecto) | "¿Es verdad?", "verifica esto", un reel con consejos o cifras | Transcribe, separa las afirmaciones comprobables, las busca en fuentes (mejor oficiales) y responde con transcripción, tabla ✅/🟡/❌ y enlaces |
| **Ver** | "Resúmeme este vídeo", "¿qué pasa en el minuto 2?" | Saca hasta 100 fotogramas según la duración, los mira y responde citando las marcas de tiempo |

Además:

- **Corrige lo que Whisper entiende mal** ("CloudCube" → Claude Code, "bíceum" → Bizum).
- **Señala el incentivo del creador** ("comenta GUÍA y te lo mando").
- **Responde preguntas personales** que surgen del vídeo ("¿y si mi abuelo me manda 30 € por Bizum?"), avisando de que es información general.
- Funciona con **enlaces `/share/`, `/reel/` y `/p/` de Instagram**, TikTok, YouTube, X, Vimeo y [unos 1.800 sitios más](https://github.com/yt-dlp/yt-dlp/blob/master/supportedsites.md), y con **archivos de vídeo** locales.
- Usa los **subtítulos de la plataforma** cuando existen y, si no, **Whisper en local**: sin claves de API y sin enviar el audio a ningún servidor.

## Instalación

**Funciona en Windows, macOS y Linux. Solo necesitas Python 3.9 o superior.**

### La forma fácil: pídeselo a Claude

En Claude Code, pega esto:

```
Instálame esta skill: https://github.com/marte1234tt/verificar-reel.git
```

Claude la clona y la instala siguiendo [INSTALAR.md](INSTALAR.md). Después, reinicia Claude Code y listo.

### Claude Code (plugin)

```
/plugin marketplace add marte1234tt/verificar-reel
/plugin install verificar-reel@verificar-reel
```

### claude.ai

Descarga [`verificar-reel.skill`](verificar-reel.skill) y súbelo en claude.ai, en la sección de Ajustes donde se gestionan las skills. Ejecutar los scripts requiere una sesión con acceso a terminal.

### Carpeta de skills manual

macOS / Linux:
```bash
git clone https://github.com/marte1234tt/verificar-reel.git
mkdir -p ~/.claude/skills && cp -r verificar-reel/skills/verificar-reel ~/.claude/skills/
python3 ~/.claude/skills/verificar-reel/scripts/preparar.py --comprobar
```

Windows (PowerShell):
```powershell
git clone https://github.com/marte1234tt/verificar-reel.git
New-Item -ItemType Directory -Force "$env:USERPROFILE\.claude\skills" | Out-Null
Copy-Item -Recurse verificar-reel\skills\verificar-reel "$env:USERPROFILE\.claude\skills\"
python "$env:USERPROFILE\.claude\skills\verificar-reel\scripts\preparar.py" --comprobar
```

## Requisitos

- **Python 3.9+** en Windows, macOS o Linux. Nada más: no hace falta instalar ffmpeg ni nada a mano.
- La primera vez, la skill crea un entorno aislado (`~/.cache/verificar-reel/venv`; en Windows, `%LOCALAPPDATA%\verificar-reel\venv`) con [yt-dlp](https://github.com/yt-dlp/yt-dlp), [faster-whisper](https://github.com/SYSTRAN/faster-whisper) e [imageio-ffmpeg](https://github.com/imageio/imageio-ffmpeg), que trae su propio ffmpeg. Tarda 1-2 minutos y descarga el modelo `small` de Whisper (unos 500 MB), que queda en caché.
- En Debian/Ubuntu puede hacer falta `sudo apt install python3-venv`.

## Uso

Pega el enlace y pregunta lo que quieras; no hace falta escribir ningún comando:

```
https://www.instagram.com/share/XXXX dime si es verdad y transcríbelo
https://youtu.be/XXXX ¿qué pasa en el minuto 1:30?
resúmeme este vídeo: https://www.tiktok.com/@cuenta/video/XXXX
```

El script también se puede usar directamente:

```bash
python3 skills/verificar-reel/scripts/preparar.py "<enlace-o-archivo>" ./salida [opciones]
```

En Windows, usa `python` en lugar de `python3`. Si Instagram o TikTok cambian y la descarga deja de funcionar, añade `--actualizar` para actualizar yt-dlp.

| Opción | Para qué |
|---|---|
| `--modo ver` | Muchos fotogramas, para entender lo que pasa (por defecto: `verificar`, ~1 cada 5 s) |
| `--inicio 1:30 --fin 2:00` | Centrarse en un tramo, con más fotogramas por segundo |
| `--resolucion 1024` | Leer letra pequeña en pantalla |
| `--max-fotogramas N` | Gastar menos tokens |
| `--forzar-whisper` | Ignorar los subtítulos de la plataforma |
| `--idioma es` / `--modelo medium` | Fijar el idioma o usar un modelo más preciso |
| `--cookies archivo.txt` / `--cookies-from-browser firefox` | Fuentes que exigen iniciar sesión (lee el aviso de abajo) |

## Limitaciones

- **Instagram limita las descargas sin sesión.** La skill reintenta sola, con las variantes `/reel/` y `/p/` y esperas de 15 y 30 s. Si sigue bloqueado, te pedirá que subas el vídeo o pegues el texto.
- **YouTube bloquea las descargas desde servidores en la nube** (error 403). Desde tu ordenador funciona.
- **Los veredictos dependen de las fuentes encontradas.** Revisa los enlaces antes de tomar decisiones importantes; en temas fiscales, legales o de salud, consulta a un profesional.

## ⚠️ Cookies e inicio de sesión

Para fuentes que exigen sesión, la skill acepta cookies, pero **nunca las usa por iniciativa propia**:

- Un `cookies.txt` o las cookies del navegador **dan acceso a tu cuenta** mientras la sesión esté abierta. No las compartas.
- Las condiciones de Instagram prohíben el acceso automatizado y tu cuenta podría quedar restringida. **Usa una cuenta secundaria.**
- La skill lee las cookies en local, solo se las pasa a yt-dlp, no las guarda y borra el archivo de la carpeta de trabajo al terminar.

## Privacidad

- Sin claves de API, sin cuentas y sin telemetría.
- **El audio no sale de tu máquina:** la transcripción es local.
- Solo hay tráfico de red al descargar el vídeo, al buscar fuentes para verificar y al descargar una vez el modelo de Whisper desde Hugging Face.

## Créditos

La idea de calcular los fotogramas según la duración y de usar primero los subtítulos viene de [/watch](https://github.com/mathiaschu/watch) (fork MIT de [bradautomates/claude-video](https://github.com/bradautomates/claude-video)). Descarga con [yt-dlp](https://github.com/yt-dlp/yt-dlp) y transcripción con [faster-whisper](https://github.com/SYSTRAN/faster-whisper).

## Licencia

[MIT](LICENSE)
