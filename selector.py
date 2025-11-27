import cv2
import json
import os

VIDEO_PATH = "parking.mp4"          # nombre de tu video
OUT_JSON = "bounding_boxes.json"    # se guardarán aquí las plazas

rects = []
drawing = False
start_point = None
current_rect = None

def mouse_callback(event, x, y, flags, param):
    global drawing, start_point, current_rect

    if event == cv2.EVENT_LBUTTONDOWN:
        drawing = True
        start_point = (x, y)
        current_rect = [x, y, x, y]

    elif event == cv2.EVENT_MOUSEMOVE and drawing:
        current_rect[2] = x
        current_rect[3] = y

    elif event == cv2.EVENT_LBUTTONUP:
        drawing = False
        current_rect[2] = x
        current_rect[3] = y

        x1, y1, x2, y2 = current_rect
        x1, x2 = sorted([x1, x2])
        y1, y2 = sorted([y1, y2])

        rects.append([int(x1), int(y1), int(x2), int(y2)])
        current_rect[:] = [0, 0, 0, 0]

def main():
    if not os.path.exists(VIDEO_PATH):
        print(f"❌ No encontré el video '{VIDEO_PATH}' en la carpeta.")
        return

    cap = cv2.VideoCapture(VIDEO_PATH)
    ret, frame = cap.read()
    cap.release()

    if not ret:
        print("❌ No pude leer el video.")
        return

    cv2.namedWindow("Selector de plazas")
    cv2.setMouseCallback("Selector de plazas", mouse_callback)

    print("🖱 Dibuja rectángulos sobre CADA plaza (ocupada o libre).")
    print("   d = borrar última, s = guardar, q = salir sin guardar.\n")

    global current_rect
    while True:
        show = frame.copy()

        # dibujar rects ya confirmados
        for i, (x1, y1, x2, y2) in enumerate(rects):
            cv2.rectangle(show, (x1, y1), (x2, y2), (0, 255, 0), 2)
            cv2.putText(show, str(i), (x1, y1 - 5),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 2)

        # rectángulo que se está dibujando
        if current_rect is not None:
            x1, y1, x2, y2 = current_rect
            cv2.rectangle(show, (x1, y1), (x2, y2), (0, 255, 255), 1)

        cv2.imshow("Selector de plazas", show)
        key = cv2.waitKey(20) & 0xFF

        if key == ord('q'):
            break
        elif key == ord('d'):
            if rects:
                rects.pop()
                print("🔁 Borraste la última plaza. Total:", len(rects))
        elif key == ord('s'):
            boxes = []
            for i, r in enumerate(rects):
                boxes.append({"id": i, "box": r})
            with open(OUT_JSON, "w") as f:
                json.dump(boxes, f, indent=2)
            print(f"✅ Guardado en {OUT_JSON} con {len(boxes)} plazas.")
            break

    cv2.destroyAllWindows()

if __name__ == "__main__":
    main()
