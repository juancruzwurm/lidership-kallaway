# Lidership · Kallaway

**Una skill de [Juan Cruz Wurm (@cruzwurm)](https://www.instagram.com/cruzwurm/)** para editar Reels, TikToks y Shorts con Codex en Mac.

[Descargar la skill en ZIP](https://github.com/juancruzwurm/lidership-kallaway/releases/latest/download/lidership-kallaway.zip) · [Seguime en Instagram](https://www.instagram.com/cruzwurm/)

Cuando contás algo a cámara, tu cara ocupa toda la pantalla. Cuando explicás un proceso, pasás a un recuadro y los gráficos muestran cada paso al ritmo de tu voz. El resultado es un MP4 vertical de 1080 × 1920 a 30 fps.

## Instalación en Mac

1. Descargá el ZIP y descomprimilo.
2. En Terminal, ejecutá `mkdir -p ~/.agents/skills`.
3. En Finder, presioná ⌘ ⇧ G y pegá `~/.agents/skills/`. Copiá ahí la carpeta `lidership-kallaway` completa. El archivo SKILL.md debe quedar directamente dentro de ella.
4. Prepará las dependencias y reiniciá Codex.

Necesitás Python 3 y FFmpeg con FFprobe. Si usás Homebrew, podés instalarlos con `brew install python ffmpeg`. Después ejecutá estos comandos en Terminal una sola vez.

~~~sh
cd ~/.agents/skills/lidership-kallaway
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
~~~

El renderizador usa fuentes de macOS. Para usarlo en Windows o Linux hay que adaptar las fuentes y sus rutas en scripts/render.py.

## Tu primer reel

Adjuntá una toma vertical con audio en Codex y pegá este pedido.

> Usá $lidership-kallaway para editar este video. Usá el Python de la carpeta .venv de la skill. Al explicar los pasos, mostralos uno por uno con gráficos animados. Mantené mi voz, revisá los subtítulos y entregame el MP4 final.

Codex prepara un plan de edición y el script lo convierte en video. Para personalizar los colores o el ritmo, empezá por [SKILL.md](SKILL.md). La [guía técnica](references/render.md) incluye un ejemplo del plan.

## ¿Lo probaste?

Etiquetame en Instagram como [@cruzwurm](https://www.instagram.com/cruzwurm/) así veo qué creaste. Si compartís la skill o hacés un tutorial, te agradezco que incluyas este crédito junto al enlace.

> Skill Lidership · Kallaway por [Juan Cruz Wurm (@cruzwurm)](https://www.instagram.com/cruzwurm/) · [Repositorio original](https://github.com/juancruzwurm/lidership-kallaway)
