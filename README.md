# Urbaneyes — Detección de ocupación de aparcamiento con YOLOv8

Urbaneyes es una aplicación web (Flask) que analiza un vídeo de un parking y, usando YOLOv8, detecta vehículos y calcula en tiempo real cuántas plazas están libres u ocupadas. Las zonas de cada plaza se definen previamente con un selector visual y se guardan en `bounding_boxes.json`.

**Páginas y endpoints:**
- **`/` (Welcome):** página de entrada.
- **`/dashboard`:** panel con el vídeo anotado y el conteo de plazas.
- **`/video`:** stream MJPEG del vídeo procesado.
- **`/status`:** estado en JSON `{ libres, ocupados }`.

## Requisitos
- Python 3.10 o superior (Windows).
- GPU opcional (funciona en CPU, más lento).

## Instalación
1) Crear entorno virtual (opcional pero recomendado):

```powershell
python -m venv .venv
./.venv/Scripts/Activate.ps1
```

2) Instalar dependencias:

```powershell
pip install -r requirements.txt

# Si necesitas instalar PyTorch explícitamente (CPU):
pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cpu
```

## Preparar las plazas (selector)
El archivo `selector.py` abre el primer frame del vídeo y te permite dibujar rectángulos sobre cada plaza. Al guardar, se genera `bounding_boxes.json` con las coordenadas de cada plaza.

Pasos:
- Sitúa tu vídeo en la raíz del proyecto con nombre `parking.mp4` (o ajusta la ruta en `selector.py`).
- Ejecuta el selector y guarda:

```powershell
python selector.py
```

Atajos dentro del selector:
- `d`: borrar la última plaza dibujada.
- `s`: guardar todas las plazas en `bounding_boxes.json`.
- `q`: salir sin guardar.

## Arranque rápido
1) Coloca el modelo `yolov8n.pt` en la raíz (ya incluido).
2) Asegúrate de tener `parking.mp4` y `bounding_boxes.json` correctos.
3) Arranca la app:

```powershell
python app.py
```

4) Abre en el navegador:
- `http://127.0.0.1:5000/` → bienvenida.
- `http://127.0.0.1:5000/dashboard` → panel con vídeo y conteos.

## Configuración rápida
Puedes ajustar rutas en `app.py`:
- `VIDEO_PATH`: ruta al vídeo del parking (por defecto `parking.mp4`).
- `BOXES_PATH`: ruta a `bounding_boxes.json`.
- `MODEL_PATH`: ruta al modelo YOLO (por defecto `yolov8n.pt`).

Y en `selector.py`:
- `VIDEO_PATH`: vídeo que se usará para dibujar las plazas.
- `OUT_JSON`: archivo de salida con las cajas.

## ¿Qué hace internamente?
- Carga YOLOv8 (`yolov8n.pt`) y detecta clases de coche, camión, autobús, etc.
- Proyecta las detecciones sobre las zonas de plazas definidas.
- Marca cada plaza como `LIBRE` u `OCUPADO` según:
	- El centroide del vehículo esté dentro de la plaza, o
	- La intersección área/área de la plaza supere un umbral.
- Renderiza el vídeo con anotaciones y expone el conteo en `/status`.

## Problemas comunes
- "No encontró `parking.mp4`": coloca el vídeo en la raíz o cambia `VIDEO_PATH`.
- "No pude leer el vídeo": verifica códecs y que el archivo no esté corrupto.
- Instalación de PyTorch en Windows: usa el comando de CPU anterior si no tienes CUDA.
- Rendimiento bajo en CPU: considera usar un modelo más pequeño o menos resolución.

## Estructura del proyecto
```
app.py                 # servidor Flask + lógica de detección/stream
selector.py            # herramienta para definir las plazas (bounding boxes)
bounding_boxes.json    # coordenadas de cada plaza
yolov8n.pt             # modelo YOLOv8 nano
templates/
	welcome.html         # página de bienvenida
	dashboard.html       # panel con vídeo + conteo
```

---
Sugerencias o mejoras: usa modelos más ligeros, cambia el umbral de ocupación, o integra cámara RTSP en lugar de un vídeo local.
