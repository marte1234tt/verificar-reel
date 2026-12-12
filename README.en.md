# verificar-reel

**A Claude skill that watches, transcribes and fact-checks social media videos.** Paste an Instagram reel, a TikTok or a YouTube video and ask *"is this true?"*: Claude downloads the video, transcribes it on your machine with Whisper, checks every claim against sources and gives you a verdict table.

[Versión en español](README.md)

> The skill answers in **Spanish** by default ("verificar reel" = "fact-check reel"). Claude will follow your language if you ask in English, and you can edit `SKILL.md` to change the default.

## What it does

Claude picks one of two modes based on your question:

| Mode | When | What it does |
|---|---|---|
| **Fact-check** (default) | "Is this true?", "check this", a reel with tips or numbers | Transcribes, extracts the verifiable claims, looks them up (official sources first) and replies with transcript, ✅/🟡/❌ table and links |
| **Watch** | "Summarize this video", "what happens at 2:00?" | Extracts up to 100 frames based on duration, looks at them and answers citing timestamps |

Also:

- **Fixes Whisper mishearings** of names and jargon.
- **Points out the creator's incentive** ("comment GUIDE and I'll DM you").
- Works with **Instagram `/share/`, `/reel/` and `/p/` links**, TikTok, YouTube, X, Vimeo and [~1,800 other sites](https://github.com/yt-dlp/yt-dlp/blob/master/supportedsites.md), and with **local video files**.
- Uses **platform captions** when available, otherwise **local Whisper**: no API keys, and audio never leaves your machine.

## Install

**Works on Windows, macOS and Linux. All you need is Python 3.9+.**

### The easy way: ask Claude

In Claude Code, paste:

```
Install this skill: https://github.com/marte1234tt/verificar-reel.git
```

Claude clones and installs it following [INSTALAR.md](INSTALAR.md). Then restart Claude Code.

### Claude Code (plugin)

```
/plugin marketplace add marte1234tt/verificar-reel
/plugin install verificar-reel@verificar-reel
```

### claude.ai

Download [`verificar-reel.skill`](verificar-reel.skill) and upload it in claude.ai Settings, where skills are managed. Running the scripts requires a session with terminal access.

### Manual skills folder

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

## Requirements

- **Python 3.9+** on Windows, macOS or Linux. That's it: no need to install ffmpeg.
- On first run the skill creates an isolated environment (`~/.cache/verificar-reel/venv`; on Windows `%LOCALAPPDATA%\verificar-reel\venv`) with [yt-dlp](https://github.com/yt-dlp/yt-dlp), [faster-whisper](https://github.com/SYSTRAN/faster-whisper) and [imageio-ffmpeg](https://github.com/imageio/imageio-ffmpeg), which bundles its own ffmpeg. This takes 1-2 minutes and downloads the Whisper `small` model (~500 MB, cached).
- On Debian/Ubuntu you may need `sudo apt install python3-venv`.

## Script options

```bash
python3 skills/verificar-reel/scripts/preparar.py "<url-or-file>" ./out [options]
```

On Windows use `python` instead of `python3`. If Instagram or TikTok change and downloads stop working, add `--actualizar` to update yt-dlp.

| Option | Purpose |
|---|---|
| `--modo ver` | Watch mode: many frames (default `verificar`: ~1 every 5 s) |
| `--inicio 1:30 --fin 2:00` | Focus on a section with denser frames |
| `--resolucion 1024` | Read small on-screen text |
| `--max-fotogramas N` | Spend fewer tokens |
| `--forzar-whisper` | Ignore platform captions |
| `--idioma en` / `--modelo medium` | Force language or use a more accurate model |
| `--cookies file.txt` / `--cookies-from-browser firefox` | Login-gated sources (see warning below) |

## Limitations

- **Instagram rate-limits anonymous downloads.** The skill retries on its own (`/reel/` and `/p/` variants, 15 s and 30 s waits). If it's still blocked, it asks you to upload the video or paste the text.
- **YouTube blocks downloads from cloud servers** (HTTP 403). It works from your own computer.
- **Verdicts are only as good as the sources found.** Check the links before making important decisions.

## ⚠️ Cookies and login

The skill accepts cookies for login-gated sources but **never uses them unless you ask**:

- A `cookies.txt` or your browser cookies **grant access to your account** while the session is active. Don't share them.
- Instagram's terms forbid automated access and your account could be restricted. **Use a secondary account.**
- Cookies are read locally, only passed to yt-dlp, never stored, and the file is deleted from the working folder when done.

## Credits

The duration-based frame budget and captions-first approach come from [/watch](https://github.com/mathiaschu/watch) (MIT fork of [bradautomates/claude-video](https://github.com/bradautomates/claude-video)). Downloads by [yt-dlp](https://github.com/yt-dlp/yt-dlp), transcription by [faster-whisper](https://github.com/SYSTRAN/faster-whisper).

## License

[MIT](LICENSE)
