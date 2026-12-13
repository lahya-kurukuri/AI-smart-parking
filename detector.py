"""Classical CV occupancy detector: edge density inside each slot ROI.
Swap `is_occupied` for a YOLO / CNN classifier for real-world footage."""
import cv2, json
import numpy as np

THRESHOLD = 0.02  # fraction of edge pixels that marks a slot as occupied

def is_occupied(roi):
    gray = cv2.GaussianBlur(cv2.cvtColor(roi, cv2.COLOR_BGR2GRAY), (7, 7), 0)
    edges = cv2.Canny(gray, 40, 120)
    return float(np.count_nonzero(edges)) / edges.size > THRESHOLD

def detect(image_path="lot.jpg", slots_path="slots.json"):
    img = cv2.imread(image_path)
    slots = json.load(open(slots_path))
    out = []
    for s in slots:
        m = 6  # shrink ROI to ignore painted lines
        roi = img[s["y"]+m:s["y"]+s["h"]-m, s["x"]+m:s["x"]+s["w"]-m]
        out.append({**s, "occupied": is_occupied(roi)})
    return img, out

def annotate(img, results):
    img = img.copy()
    for s in results:
        col = (0, 0, 220) if s["occupied"] else (0, 200, 0)
        cv2.rectangle(img, (s["x"], s["y"]), (s["x"]+s["w"], s["y"]+s["h"]), col, 3)
        cv2.putText(img, s["id"], (s["x"]+14, s["y"]+16), cv2.FONT_HERSHEY_SIMPLEX, 0.45, (255, 255, 255), 1)
    return img
