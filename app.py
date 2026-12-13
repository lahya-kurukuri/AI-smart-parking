import math, random, sqlite3, time
import cv2
from flask import Flask, jsonify, request, Response, send_from_directory
import detector, generate_demo

app = Flask(__name__, static_folder="static")
BASE_RATE = 2.0  # currency units per minute (demo scale)

db = sqlite3.connect("parking.db", check_same_thread=False)
db.execute("""CREATE TABLE IF NOT EXISTS sessions(
    id INTEGER PRIMARY KEY, plate TEXT, slot TEXT, t_in REAL, t_out REAL, fee REAL)""")
db.commit()

def current():
    return detector.detect()

def price_multiplier(occ):
    return 2.0 if occ > 0.8 else 1.5 if occ > 0.5 else 1.0   # dynamic pricing

def taken_slots():
    return {r[0] for r in db.execute("SELECT slot FROM sessions WHERE t_out IS NULL")}

@app.route("/")
def home():
    return send_from_directory("static", "index.html")

@app.route("/lot.jpg")
def lot():
    img, slots = current()
    return Response(cv2.imencode(".jpg", detector.annotate(img, slots))[1].tobytes(), mimetype="image/jpeg")

@app.route("/api/status")
def status():
    _, slots = current()
    active = db.execute("SELECT plate, slot, t_in FROM sessions WHERE t_out IS NULL").fetchall()
    taken = {a[1] for a in active}
    for s in slots:
        s["reserved"] = s["id"] in taken and not s["occupied"]
    occupied = sum(s["occupied"] for s in slots)
    occ = occupied / len(slots)
    return jsonify(slots=slots, total=len(slots), occupied=occupied,
                   free=sum(1 for s in slots if not s["occupied"] and not s["reserved"]),
                   occupancy=round(occ * 100), multiplier=price_multiplier(occ),
                   rate=BASE_RATE * price_multiplier(occ),
                   active=[{"plate": p, "slot": s, "minutes": round((time.time() - t) / 60, 1)} for p, s, t in active],
                   revenue=db.execute("SELECT COALESCE(SUM(fee),0) FROM sessions").fetchone()[0])

@app.route("/api/simulate", methods=["POST"])
def simulate():
    generate_demo.generate(fill=random.uniform(0.2, 0.95))
    return jsonify(ok=True)

@app.route("/api/entry", methods=["POST"])
def entry():
    plate = (request.json or {}).get("plate", "").upper().strip()
    if not plate:
        return jsonify(error="Plate required"), 400
    if db.execute("SELECT 1 FROM sessions WHERE plate=? AND t_out IS NULL", (plate,)).fetchone():
        return jsonify(error="Vehicle already parked"), 409
    _, slots = current()
    taken = taken_slots()
    free = [s for s in slots if not s["occupied"] and s["id"] not in taken]
    if not free:
        return jsonify(error="Lot full"), 409
    db.execute("INSERT INTO sessions(plate, slot, t_in) VALUES(?,?,?)", (plate, free[0]["id"], time.time()))
    db.commit()
    return jsonify(plate=plate, slot=free[0]["id"])

@app.route("/api/exit", methods=["POST"])
def exit_():
    plate = (request.json or {}).get("plate", "").upper().strip()
    row = db.execute("SELECT id, t_in FROM sessions WHERE plate=? AND t_out IS NULL", (plate,)).fetchone()
    if not row:
        return jsonify(error="No active session"), 404
    _, slots = current()
    mult = price_multiplier(sum(s["occupied"] for s in slots) / len(slots))
    minutes = max(1, math.ceil((time.time() - row[1]) / 60))
    fee = round(minutes * BASE_RATE * mult, 2)
    db.execute("UPDATE sessions SET t_out=?, fee=? WHERE id=?", (time.time(), fee, row[0]))
    db.commit()
    return jsonify(plate=plate, minutes=minutes, fee=fee)

if __name__ == "__main__":
    generate_demo.generate(seed=1)
    app.run(host="127.0.0.1", port=8080, debug=False)
