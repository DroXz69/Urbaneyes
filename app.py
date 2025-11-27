from flask import Flask, render_template, Response, jsonify
import cv2
import threading
import time
import json
from ultralytics import YOLO


# CONFIGURACIÓN GENERAL

VIDEO_PATH = "parking.mp4"
BOXES_PATH = "bounding_boxes.json"
MODEL_PATH = "yolov8n.pt"

app = Flask(__name__)


# CARGAR YOLO

model = YOLO(MODEL_PATH)


# CARGAR PLAZAS

with open(BOXES_PATH, "r") as f:
    data = json.load(f)
    ZONES = [z["box"] for z in data]

# VARIABLES 
frame_global = None
libres_global = 0
ocupados_global = 0



# FUNCIONES DE DETECCIÓN

def intersection_over_area(boxA, boxB):
    xA = max(boxA[0], boxB[0])
    yA = max(boxA[1], boxB[1])
    xB = min(boxA[2], boxB[2])
    yB = min(boxA[3], boxB[3])

    inter = max(0, xB - xA) * max(0, yB - yA)
    if inter <= 0:
        return 0.0

    areaA = (boxA[2] - boxA[0]) * (boxA[3] - boxA[1])
    return inter / float(areaA)


def plaza_ocupada(zone_box, cars):
    zx1, zy1, zx2, zy2 = zone_box

    for car in cars:
        cx1, cy1, cx2, cy2 = car
        car_box = [cx1, cy1, cx2, cy2]

        cx = (cx1 + cx2) / 2
        cy = (cy1 + cy2) / 2
        centro = (zx1 <= cx <= zx2) and (zy1 <= cy <= zy2)

        iou = intersection_over_area(zone_box, car_box)

        if centro or iou >= 0.08:
            return True

    return False



# Hilo DETECCIÓN

def detector_thread():
    global frame_global, libres_global, ocupados_global

    cap = cv2.VideoCapture(VIDEO_PATH)

    while True:
        ret, frame = cap.read()
        if not ret:
            cap.set(cv2.CAP_PROP_POS_FRAMES, 0)
            continue

        result = model(frame, verbose=False)[0]

        cars = []
        for b, cls in zip(result.boxes.xyxy, result.boxes.cls):
            if int(cls) in [2, 3, 5, 7]:
                cars.append(b.cpu().numpy())

        libres = 0
        ocupados = 0

        for idx, (x1, y1, x2, y2) in enumerate(ZONES):
            zone_box = [x1, y1, x2, y2]
            ocupado = plaza_ocupada(zone_box, cars)

            color = (0, 0, 255) if ocupado else (0, 255, 0)
            label = "OCUPADO" if ocupado else "LIBRE"

            if ocupado:
                ocupados += 1
            else:
                libres += 1

            cv2.rectangle(frame, (x1, y1), (x2, y2), color, 2)
            cv2.putText(frame, f"{idx} {label}", (x1, y1 - 4),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.45, color, 1)

        cv2.rectangle(frame, (0, 0), (500, 40), (0, 0, 0), -1)
        cv2.putText(frame, f"Libres: {libres}  Ocupados: {ocupados}",
                    (10, 28), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255,255,255), 2)

        frame_global = frame
        libres_global = libres
        ocupados_global = ocupados

        time.sleep(0.03)



def video_stream():
    global frame_global
    while True:
        if frame_global is not None:
            ret, buffer = cv2.imencode(".jpg", frame_global)
            frame = buffer.tobytes()

            yield (b"--frame\r\n"
                   b"Content-Type: image/jpeg\r\n\r\n" + frame + b"\r\n")

        time.sleep(0.03)



@app.route("/")
def welcome():
    return render_template("welcome.html")

@app.route("/dashboard")
def dashboard():
    return render_template("dashboard.html")

@app.route("/video")
def video():
    return Response(
        video_stream(),
        mimetype="multipart/x-mixed-replace; boundary=frame"
    )

@app.route("/status")
def status():
    return jsonify({
        "libres": libres_global,
        "ocupados": ocupados_global
    })



if __name__ == "__main__":
    hilo = threading.Thread(target=detector_thread, daemon=True)
    hilo.start()

    app.run(host="127.0.0.1", port=5000, debug=False)
