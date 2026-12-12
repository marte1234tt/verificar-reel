# Instalar verificar-reel (instrucciones para Claude)

> **Para el usuario:** pásale a Claude el enlace `https://github.com/marte1234tt/verificar-reel.git` y dile *"instálame esta skill"*. Claude sigue estos pasos.
>
> **Para Claude:** este archivo explica cómo instalar la skill según dónde estés. Sigue la sección que corresponda, explica al usuario cada paso que modifique su ordenador antes de hacerlo y, al terminar, dile cómo empezar a usarla.

## A. Claude Code (terminal, app de escritorio o IDE) en Windows, macOS o Linux

Puedes hacerlo tú con la terminal:

1. **Comprueba Python 3.9+:** `python3 --version` (en Windows, `python --version` o `py --version`). Si no hay Python, dile al usuario que lo instale desde https://www.python.org/downloads/ (en Windows, marcando "Add python.exe to PATH") o con `brew install python` / `winget install Python.Python.3.12` / `sudo apt install python3 python3-venv`.
2. **Descarga el repositorio** en una carpeta temporal:
   - Con git: `git clone --depth 1 https://github.com/marte1234tt/verificar-reel.git`
   - Sin git: descarga y descomprime `https://github.com/marte1234tt/verificar-reel/archive/refs/heads/main.zip`
3. **Copia la carpeta de la skill** a la carpeta de skills personales del usuario:
   - macOS / Linux: `skills/verificar-reel` → `~/.claude/skills/verificar-reel`
   - Windows: `skills\verificar-reel` → `%USERPROFILE%\.claude\skills\verificar-reel`

   Crea `~/.claude/skills` si no existe. Si ya hay una versión anterior, sustitúyela.
4. **Prepara las dependencias** (1-2 min, solo la primera vez; instala yt-dlp, Whisper y ffmpeg en un entorno aislado, sin tocar el Python del sistema):
   - macOS / Linux: `python3 ~/.claude/skills/verificar-reel/scripts/preparar.py --comprobar`
   - Windows: `python "%USERPROFILE%\.claude\skills\verificar-reel\scripts\preparar.py" --comprobar`

   Debe terminar con `OK: entorno listo`. En Debian/Ubuntu, si falla por `venv`, dile al usuario que ejecute `sudo apt install python3-venv` y repite.
5. **Borra la carpeta temporal** del paso 2.
6. **Dile al usuario** que reinicie Claude Code (o abra una conversación nueva) para que cargue la skill, y que después basta con pegar un enlace y preguntar *"¿es verdad?"*.

**Alternativa como plugin**, que el usuario escribe él mismo (Claude no puede ejecutar comandos `/`):

```
/plugin marketplace add marte1234tt/verificar-reel
/plugin install verificar-reel@verificar-reel
```

## B. claude.ai o la app de Claude (chat)

Desde el chat no puedes instalar skills por tu cuenta. Explícale al usuario:

1. Descargar `verificar-reel.skill` desde https://github.com/marte1234tt/verificar-reel (botón *Download raw file*).
2. Subirlo en claude.ai, en la sección de Ajustes donde se gestionan las skills, con la ejecución de código activada.
3. Avisa de que, en el chat, la skill depende de que el entorno de ejecución de código tenga acceso a internet para descargar vídeos y paquetes. Si no lo tiene, puede subir el vídeo como archivo o pegar el texto, o usar la skill en Claude Code.

## C. Sesiones de Claude Code en la nube

Igual que la sección A (Linux). Ten en cuenta que YouTube suele bloquear las descargas desde servidores en la nube (error 403); Instagram y TikTok funcionan, con algún reintento.

## Comprobar que funciona

Con cualquier vídeo corto, por ejemplo uno que el usuario te pase:

```bash
python3 <carpeta-de-la-skill>/scripts/preparar.py "<enlace>" "<carpeta-temporal>/prueba"
```

Debe imprimir `=== METADATOS ===`, `=== FOTOGRAMAS ===` y `=== TRANSCRIPCIÓN ===`.

## Desinstalar

Borra la carpeta de la skill (`~/.claude/skills/verificar-reel`) y el entorno (`~/.cache/verificar-reel`; en Windows, `%LOCALAPPDATA%\verificar-reel`). El modelo de Whisper queda en la caché de Hugging Face (`~/.cache/huggingface`) por si otra herramienta lo usa; se puede borrar también.
