"""Creates a synthetic top-view parking lot image + slot coordinates."""
import cv2, json, random
import numpy as np

COLS, ROWS, SW, SH = 8, 2, 70, 120

def slot_layout():
    slots, n = [], 1
    for r in range(ROWS):
        for c in range(COLS):
            slots.append({"id": f"S{n:02d}", "x": 30 + c * (SW + 6), "y": 30 + r * (SH + 70), "w": SW, "h": SH})
            n += 1
    return slots

def generate(path="lot.jpg", fill=0.5, seed=None):
    rnd = random.Random(seed)
    slots = slot_layout()
    img = np.full((420, 640, 3), 110, np.uint8)
    img = cv2.add(img, np.random.normal(0, 6, img.shape).astype(np.int16).clip(0, 255).astype(np.uint8))
    for s in slots:
        x, y, w, h = s["x"], s["y"], s["w"], s["h"]
        cv2.rectangle(img, (x, y), (x + w, y + h), (230, 230, 230), 2)
        if rnd.random() < fill:
            color = tuple(rnd.randint(30, 230) for _ in range(3))
            cv2.rectangle(img, (x + 8, y + 10), (x + w - 8, y + h - 10), color, -1)
            cv2.rectangle(img, (x + 14, y + 30), (x + w - 14, y + 55), (40, 40, 40), -1)   # windshield
            cv2.rectangle(img, (x + 14, y + 80), (x + w - 14, y + 98), (40, 40, 40), -1)   # rear window
    cv2.imwrite(path, img)
    json.dump(slots, open("slots.json", "w"))
    return path

if __name__ == "__main__":
    generate(seed=1); print("Created lot.jpg and slots.json")
