# AI Smart Parking Management System

Computer-vision slot detection + web dashboard + billing with demand-based dynamic pricing.

## Screenshots

![Slot allocation](allocation.png)
![Exit and billing](exit.png)

## Run
    pip install -r requirements.txt
    python generate_demo.py      # synthetic lot image (lot.jpg, slots.json)
    python app.py                # open http://127.0.0.1:8080

## Structure
- generate_demo.py – synthetic top-view lot (16 slots) so no dataset is needed
- detector.py      – OpenCV edge-density occupancy detector (per-slot ROI)
- app.py           – Flask API, SQLite sessions, billing, dynamic pricing
- static/index.html – live dashboard (slot grid, stats, entry/exit)

## Dynamic pricing
Occupancy >50% → ×1.5, >80% → ×2 of the base per-minute rate.

## Extensions
1. Replace `is_occupied` with a YOLOv8 / CNN model trained on PKLot or your own footage.
2. Add ANPR: YOLO plate detector + EasyOCR at the gate to fill `plate` automatically.
3. Forecast occupancy (Prophet/LSTM) from logged history.
4. Use a real camera: `cv2.VideoCapture(0)` and mark slot boxes on a frame.
