
import time
from flask import Flask, jsonify, send_from_directory, request

app = Flask(__name__)

latest_metrics = {}
last_updated_at = None


@app.route("/")
def home():
    return send_from_directory("../frontend", "index.html")


@app.route("/api/status")
def status():
    return jsonify({
        "project": "TANISHAA",
        "status": "online",
        "message": "Backend is responding!"
    })


@app.route("/api/metrics", methods=["POST"])
def receive_metrics():
    global latest_metrics, last_updated_at
    data = request.get_json(silent=True)
    if isinstance(data, dict):
        latest_metrics = data
        last_updated_at = time.time()
    return jsonify({"message": "Metrics received successfully!", "data": latest_metrics})


@app.route("/api/metrics", methods=["GET"])
def get_metrics():
    alerts = []
    cpu = latest_metrics.get("cpu")
    ram = latest_metrics.get("ram")
    disk = latest_metrics.get("disk")
    battery = latest_metrics.get("battery")

    if isinstance(cpu, (int, float)) and cpu > 80:
        alerts.append({"id": "cpu-high", "level": "error", "title": "Critical: High CPU Usage", "detail": f"CPU is at {cpu}%."})
    if isinstance(disk, (int, float)) and disk > 85:
        alerts.append({"id": "disk-high", "level": "error", "title": "Critical: Low Disk Space", "detail": f"Disk (C:) is at {disk}%."})
    if isinstance(ram, (int, float)) and ram > 85:
        alerts.append({"id": "ram-high", "level": "warning", "title": "High RAM Usage", "detail": f"RAM is at {ram}%."})
    if isinstance(battery, (int, float)) and battery < 20:
        alerts.append({"id": "bat-low", "level": "warning", "title": "Low Battery", "detail": f"Battery is at {battery}%."})

    age_sec = round(time.time() - last_updated_at, 1) if last_updated_at else None
    return jsonify({
        **latest_metrics,
        "alerts": alerts,
        "age_sec": age_sec
    })


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=True)