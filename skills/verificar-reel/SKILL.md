---
name: verificar-reel
description: Ve, transcribe y verifica vídeos de redes sociales y de la web (reels de Instagram, TikTok, YouTube y Shorts, X, Vimeo y unos 1.800 sitios más, o un archivo de vídeo). Úsala siempre que el usuario pegue un enlace a un vídeo o suba uno, tanto si pregunta "¿es verdad?", "¿esto es cierto?", "verifica esto" o "transcríbelo" como si pregunta qué dice o qué pasa en el vídeo ("resúmeme este vídeo", "¿qué hace en el minuto 2?", "¿qué marca sale?"), aunque no pida la transcripción. También para saber si un consejo viral (de dinero, impuestos, IA, salud o tecnología) es fiable.
---

# Verificar reel (y ver vídeos)

Claude no puede ver vídeos y Instagram no deja abrirlos sin sesión. Por eso un script descarga el vídeo, saca fotogramas con su marca de tiempo y consigue la transcripción: usa los subtítulos de la plataforma si existen y, si no, Whisper en local, sin claves ni APIs. Con eso hay dos tareas posibles:

- **Modo verificar** (por defecto): el usuario quiere saber **qué dice exactamente y si es verdad**. Lo importante es la transcripción y las fuentes; bastan unos pocos fotogramas para leer el texto en pantalla.
- **Modo ver**: el usuario pregunta **qué pasa o qué se ve** (un tutorial, una escena, un minuto concreto). Hacen falta muchos más fotogramas, porque la respuesta está en la imagen.

Elige el modo por la pregunta. Si pega un reel con consejos, cifras o noticias, aunque solo pregunte "¿y esto?", es modo verificar. Si pide un resumen o pregunta por algo visual, es modo ver. Puedes combinarlos: ver primero y verificar después lo que afirme.

## 1. Preparar el vídeo

Usa una carpeta de trabajo nueva por vídeo (en el scratchpad o en una carpeta temporal):

```bash
python3 "<ruta-de-esta-skill>/scripts/preparar.py" "<enlace-o-archivo>" "<carpeta>/video-<algo-único>" [opciones]
```

En **Windows** usa `python` o `py` en lugar de `python3` (allí `python3` suele abrir la Microsoft Store), y comillas dobles en las rutas.

| Opción | Para qué |
|---|---|
| `--modo ver` | Muchos fotogramas según la duración: ~1 por segundo hasta 30 s; 40 hasta 1 min; 60 hasta 3 min; 80 hasta 10 min; tope de 100 y de 2 por segundo. Sin esta opción (modo verificar) saca uno cada ~5 s, hasta 15. |
| `--inicio T --fin T` | Centrarse en un tramo (`SS`, `MM:SS`, `HH:MM:SS`). Saca más fotogramas por segundo y filtra la transcripción a ese tramo. Úsalo cuando pregunten por un momento concreto o el vídeo dure más de ~10 min. |
| `--resolucion 1024` | Para leer letra pequeña en pantalla. Cuesta unas 4 veces más tokens por fotograma. |
| `--max-fotogramas N` | Bajar el tope para gastar menos tokens. |
| `--forzar-whisper` | Ignorar los subtítulos de la plataforma, por ejemplo si son automáticos y malos. |
| `--idioma es` / `--modelo medium` | Fijar el idioma o usar un modelo más preciso y más lento. |
| `--cookies archivo.txt` / `--cookies-from-browser firefox` | Fuentes que exigen sesión. Lee antes el apartado de cookies. |

- Solo necesita **Python 3.9+**, en Windows, macOS o Linux. La primera vez crea un entorno aislado (`~/.cache/verificar-reel/venv`; en Windows, `%LOCALAPPDATA%\verificar-reel\venv`) con `yt-dlp`, `faster-whisper` e `imageio-ffmpeg`, que trae su propio ffmpeg. Tarda 1-2 min. Si en Debian/Ubuntu falla por falta de `venv`, indica al usuario `sudo apt install python3-venv`.
- Si una descarga que antes funcionaba empieza a fallar con errores raros del extractor (Instagram y TikTok cambian a menudo), repite con `--actualizar` delante de los argumentos para actualizar yt-dlp.
- Acepta enlaces `/share/`, `/reel/` y `/p/` de Instagram, cualquier enlace que soporte yt-dlp y archivos locales (`.mp4`, `.mov`, `.mkv`, `.webm`...). Si el usuario sube un vídeo, pásale la ruta del archivo.
- Imprime los metadatos (título, autor, cuenta, descripción, fecha, vistas, likes, comentarios, duración), la lista de fotogramas con `t=MM:SS` y la transcripción, indicando su fuente.
- Si el sistema de permisos bloquea la descarga, explica para qué la necesitas y deja que el usuario decida; no intentes rodear el bloqueo.

**Mira los fotogramas** con Read, en paralelo en un solo mensaje. En modo verificar mira 3-5 elegidos: el inicio, los momentos con cifras o nombres y el final. En modo ver míralos todos y relaciona cada uno con la transcripción por su marca de tiempo.

Si ya preparaste ese vídeo en la conversación y preguntan otra cosa, responde con lo que tienes. Solo vuelve a ejecutar el script si necesitas otro tramo o más detalle, y entonces con `--inicio/--fin` en la misma carpeta: reutiliza `video.mp4` sin descargar de nuevo.

### Si la descarga falla por login o por límite

El script ya reintenta solo con Instagram, con las variantes `/reel/` y `/p/` y esperas de 15 y 30 s. Si aun así imprime `NECESITA_LOGIN`, ofrece al usuario, por este orden:

1. **Subir el vídeo** o **pegar el texto**. Es lo más sencillo y lo más seguro.
2. **Cookies**, solo si lo prefiere y entiende lo que implica: un `cookies.txt` o las cookies del navegador **dan acceso a su cuenta** mientras la sesión siga abierta. Explícaselo así:
   - En su propio ordenador: `--cookies-from-browser firefox` (o chrome, safari, edge, brave). Chrome tiene que estar cerrado del todo; en macOS puede salir un aviso del Llavero, al que hay que darle "Permitir"; Safari necesita "Acceso total al disco" para la terminal. Firefox suele funcionar sin cerrarlo.
   - En una sesión en la nube no hay navegador, así que solo vale un `cookies.txt` exportado con una extensión ("Get cookies.txt LOCALLY" en Chrome o "cookies.txt" en Firefox). Recomiéndale **una cuenta secundaria** y borrar el archivo al terminar.
   - No uses cookies sin que el usuario lo pida, no las guardes en memoria, no las copies a otro sitio y borra el archivo de la carpeta de trabajo al acabar.

## 2. Limpiar la transcripción

Whisper confunde nombres propios y anglicismos. Corrígelos con el contexto, la descripción del post y los fotogramas, y di qué corregiste en una nota breve. Ejemplos reales: "Cloud Code" / "CloudCube" / "CloudCut" → Claude Code; "bíceum" → Bizum; "Skill Spectre" → SkillSpector. Respeta el habla original: si el creador dice "pagás", queda "pagás". Los subtítulos automáticos de YouTube no llevan puntuación: añádela al citarlos.

## 3. Modo verificar: comprobar las afirmaciones

1. Separa el vídeo en **afirmaciones comprobables**: cifras, fechas, "acaba de salir", "es gratis", "Hacienda te pilla", "X es mejor que Y". Ignora opiniones sin contenido verificable.
2. Busca cada una en la web y lanza a la vez las búsquedas independientes. Prefiere fuentes primarias: organismos oficiales (BOE, AEAT, ministerios), la documentación o el repositorio oficial del producto, el estudio original. Usa los medios como apoyo y desconfía de los titulares sensacionalistas.
3. Revisa lo que los reels suelen exagerar:
   - **Fechas:** ¿"acaba de salir" algo que tiene meses?
   - **"Gratis" / "open source":** ¿hay límites, periodos de prueba o licencias restrictivas?
   - **Cifras del propio autor** frente a pruebas independientes.
   - **"Mató a X":** ¿qué dicen los rankings?
   - **Miedo fiscal o legal:** ¿a quién aplica realmente la norma?
4. Fíjate en el incentivo del creador: "comenta GUÍA/FISCAL/ENCHUFE y te lo mando" busca alcance, y los asesores que asustan buscan clientes. Menciónalo en una línea, sin atacar a la persona.

### Formato de respuesta (modo verificar)

```markdown
[Veredicto en una o dos frases: ¿es verdad, a medias o falso?]

**Datos del reel:** @cuenta ("Nombre"), publicado el [fecha], [duración] s, ~[likes] likes y [comentarios] comentarios. [Una línea sobre el incentivo del creador, si lo hay.]

## Transcripción

> **[0:00]** ...
> **[0:08]** ...

*(Transcripción automática con [Whisper / subtítulos de la plataforma]; puede tener algún error pequeño. [Correcciones hechas, si las hubo.])*

## ¿Es verdad?

| Lo que dice | Veredicto |
|---|---|
| ... | ✅ **Verdad.** Explicación breve con el dato concreto. |
| ... | 🟡 **A medias / Exagerado.** Qué parte es cierta y qué no. |
| ... | ❌ **Falso.** Qué es lo correcto. |

[Conclusión práctica en 1-3 frases: qué hacer con esa información.]

El vídeo y la transcripción están en `[ruta completa de la carpeta]`.

Fuentes:
- [Título](url)
```

- En la transcripción, agrupa por ideas en vez de copiar cada línea de Whisper.
- El veredicto va en negrita al principio de cada celda, seguido de una explicación corta con el dato que lo demuestra.
- Si las fuentes se contradicen, dilo en lugar de elegir una a ciegas.
- Pon siempre las fuentes como enlaces markdown.

## 4. Modo ver: responder sobre el vídeo

- Si hay una pregunta concreta, respóndela directamente y cita las marcas de tiempo ("en 1:42 aparece...").
- Si no la hay, resume: de qué va, la estructura por partes con sus tiempos, los momentos clave, lo que se ve y lo que se dice.
- Basa la respuesta en lo que viste y oíste, no en el título. Si algo no se distingue en los fotogramas, dilo y ofrece repetir ese tramo con `--inicio/--fin` o `--resolucion 1024`.
- Si el vídeo hace afirmaciones dudosas, coméntalo en una línea y ofrece verificarlas.

## 5. Preguntas personales que siguen al vídeo

Es habitual que el usuario pregunte cómo le afecta ("si mi abuelo me manda 30 € por Bizum, ¿pasa algo?"). Respóndelo en una sección propia, empezando por la respuesta directa ("En la práctica, no va a pasar nada") y siguiendo con las razones y el matiz técnico si existe. En temas fiscales, legales o de salud, añade una línea de que es información general, no asesoramiento personalizado, y cuándo convendría consultar a un profesional.

Si pide un comentario para responder al vídeo, que sea respetuoso, con datos y con la fuente citada por su nombre: Instagram suele ocultar los comentarios con enlaces.

## 6. Limpieza

La carpeta de trabajo contiene el vídeo, los fotogramas y el audio. Déjala mientras el usuario pueda hacer más preguntas sobre ese vídeo y bórrala si ya no hace falta, siempre si contiene un `cookies.txt`.

*Ideas de fotogramas por duración y subtítulos primero tomadas de [/watch](https://github.com/mathiaschu/watch) (fork MIT de bradautomates/claude-video).*
