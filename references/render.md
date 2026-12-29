# Producción local en macOS

Usá el directorio que contiene SKILL.md como S. El programa requiere FFmpeg, FFprobe, Python 3 con NumPy, OpenCV y Pillow y las fuentes de macOS. Activá la .venv de la skill antes de ejecutar los comandos. No requiere el proyecto de ejemplo ni las otras skills.

## Preparación

- Inspeccioná la rotación y el rango de color con ffprobe. Para 1080 × 1920 a 30 fps constantes, con audio, se puede usar la toma directamente. Tratá HDR o log antes de normalizar. Para otro encuadre, diseñá el recorte según el rostro y los rótulos. La receta siguiente se aplica solo a una fuente SDR 9:16.
- Si la grabación tiene textos incrustados, localizá en varios cuadros el intervalo vertical libre entre ellos. Usá sus coordenadas después de normalizar. La referencia admitía y=534–1242. Elegí los límites de cada nueva toma. No descartes ojos, boca ni una demostración manual esencial. Si no hay sitio, cambiá de plano o pedí la toma limpia cuando sea imprescindible.
- Conseguí tiempos de palabra del audio o texto original. Usá transcripción local verificada en español. Si tenés Whisper CLI y un modelo multilingüe, podés usarlo con -l es, -oj y -ml 1. No uses un modelo .en para español. Agrupá los subtokens por palabra, corregí errores y convertí milisegundos a segundos. Verificá que el tiempo esté en la escala de la toma editada.

~~~sh
ffmpeg -n -i "$INPUT" -vf "fps=30,scale=1080:1920:flags=lanczos,setsar=1" -c:v libx264 -crf 15 -pix_fmt yuv420p -c:a aac -ar 48000 toma.mp4
python3 "$S/scripts/render.py" toma.mp4 plan.json salida.mp4
ffprobe -v error -show_entries stream=codec_name,width,height,duration,nb_frames salida.mp4
ffmpeg -v error -i salida.mp4 -f null -
ffmpeg -i salida.mp4 -ac 1 -af "aformat=channel_layouts=mono,ebur128=peak=true" -f null -
~~~

## Plan JSON

El ejemplo muestra la sintaxis para una toma de más de cinco segundos. Reemplazá todo el contenido con el de la nueva toma. Las palabras se cargan desde un archivo relativo al plan o como lista. Cada tiempo está en segundos desde cero. Cada plano termina al comenzar el siguiente. El último dura hasta el final de la grabación. La lista de palabras debe cubrir todo lo hablado cuando se necesiten subtítulos.

~~~json
{
  "embedded": false,
  "band": [300, 950],
  "words": [{"start": 0, "end": 0.38, "text": "¿Cómo"}, {"start": 0.38, "end": 0.8, "text": "empezás?", "emphasis": true}],
  "beats": [
    {"start": 0, "kind": "list", "title": ["Tu primera", "idea", "en tres pasos"], "items": ["Elegí una pregunta", "Grabá la respuesta", "Publicala"]},
    {"start": 3, "kind": "face"},
    {"start": 5, "kind": "knot", "title": ["Una tarea", "simple", "para hoy"], "resolve": true, "tag": "Primer paso"}
  ]
}
~~~

- **face** muestra el video completo. Con embedded en true se desactiva la segunda capa de texto en este modo. En cualquier bloque, captions en false oculta la capa añadida y band modifica el recorte del recuadro. Para tomas con texto incrustado que quede visible en el recuadro usá captions en false.
- Todo gráfico lleva title con tres cadenas, la parte en negrita, la cursiva opcional y la línea resaltada. Tag opcional con la clave tag. Mantené los textos breves. En la plantilla de 1080 × 1920, los centros de título son y=128 e y=203. El diagrama se desarrolla entre y=260 e y=1190. Subtítulo gráfico centrado a y=1285 en blanco de 52 px o cursiva de 64 px. El recuadro empieza en x=72, y=1401 y mide 936 × 519. A 30 fps las entradas suelen durar 8–16 cuadros.
- **flow** y **list** usan items con una a cinco frases breves. **compare** usa dos columnas, por ejemplo `"items":[["Antes",["Borrador","Correcciones"]],["Ahora",["Grabación","Publicación"]]]`. Hasta tres filas por columna.
- **knot** usa resolve en true para simplificar o false para enredar. **cta** usa handle y cta con el texto de cierre real.
- **media** usa src con una ruta de imagen o video relativa al plan y offset opcional en segundos. Extraé y prepará solo el fragmento autorizado, sin croma ni subtítulos duplicados. Su duración debe cubrir el bloque desde offset. La pista de sonido de ese recurso se descarta.
- El programa respeta el color y la voz de la toma. Para efectos y ecualización creá antes una mezcla local con voz y efectos de la duración exacta del video. Indicá su ruta con la clave mix al nivel raíz. Evitá duplicar la voz o usar la pista de una referencia. La herramienta rechaza un archivo de salida existente.
- Para probar un fragmento, prepará una copia corta con tiempos y plan coherentes. Verificá que no se pierdan palabras ni se repitan fotogramas entre cortes. Mirá la prueba a tamaño móvil y a 100 %. No reutilices el texto del ejemplo como contenido ni el archivo de consulta como imagen de apoyo.
