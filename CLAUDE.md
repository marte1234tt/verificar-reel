# verificar-reel

Este repositorio contiene una skill para Claude (`skills/verificar-reel/`).

Si el usuario te ha pedido **instalar** la skill, sigue [INSTALAR.md](INSTALAR.md): explica cada paso que cambie su ordenador antes de hacerlo y, al terminar, dile que reinicie Claude Code.

Si vas a **modificar** la skill: el código está en `skills/verificar-reel/scripts/` (`preparar.py` crea el entorno y lanza `video.py`). Debe seguir funcionando en Windows, macOS y Linux solo con Python 3.9+. Tras cambiarla, vuelve a generar `verificar-reel.skill` (zip de la carpeta `verificar-reel/`).
