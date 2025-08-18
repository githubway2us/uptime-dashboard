from flask import Flask, render_template, request, redirect, url_for
import requests, threading, time, json, os

app = Flask(__name__)

# ค่ากำหนด
INTERVAL = 5 * 60   # ยิงทุก 5 นาที
RETRY_COUNT = 3
TIMEOUT = 10
DATA_FILE = "data.json"

# URL เริ่มต้นที่จะยิง
DEFAULT_URLS = [
    "https://travel-2975.onrender.com",
    "https://pricebtceth.onrender.com",
    "https://expensepro-1.onrender.com",
    "https://expensepro-wabu.onrender.com",
    "https://pos-rrim.onrender.com",
    "https://uptime-dashboard-746l.onrender.com"
]

# โหลด data เก่า
if os.path.exists(DATA_FILE):
    with open(DATA_FILE, "r") as f:
        STATUS_HISTORY = json.load(f)
else:
    STATUS_HISTORY = {}

# เพิ่ม DEFAULT_URLS ถ้าไม่มี
for url in DEFAULT_URLS:
    if url not in STATUS_HISTORY:
        STATUS_HISTORY[url] = []

# -----------------------
# Utility
# -----------------------
def get_urls():
    """ดึงรายชื่อ URL ที่มีอยู่"""
    return list(STATUS_HISTORY.keys())

def save_data():
    """บันทึก STATUS_HISTORY ลงไฟล์"""
    with open(DATA_FILE, "w") as f:
        json.dump(STATUS_HISTORY, f, indent=2, ensure_ascii=False)

def normalize_url(url: str) -> str:
    """เติม http/https ให้ URL ถ้าไม่ได้ใส่มา"""
    if not url.startswith("http://") and not url.startswith("https://"):
        url = "https://" + url
    return url

# -----------------------
# Monitoring
# -----------------------
def ping_url(url):
    status = "Fail"
    response_time = None
    for attempt in range(1, RETRY_COUNT + 1):
        try:
            start = time.time()
            r = requests.get(url, timeout=TIMEOUT)
            response_time = round((time.time() - start) * 1000)  # ms
            if r.status_code == 200:
                status = "UP"
            else:
                status = f"Warning ({r.status_code})"
            break
        except Exception:
            time.sleep(2)

    # บันทึกผล
    if url not in STATUS_HISTORY:
        STATUS_HISTORY[url] = []
    STATUS_HISTORY[url].append({
        "timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
        "status": status,
        "response_time": response_time
    })

    # เก็บเฉพาะ 500 records ล่าสุด
    STATUS_HISTORY[url] = STATUS_HISTORY[url][-500:]
    save_data()

def monitor_loop():
    """วนยิง URL ทั้งหมด"""
    while True:
        for url in get_urls():
            ping_url(url)
        time.sleep(INTERVAL)

# start monitoring thread
threading.Thread(target=monitor_loop, daemon=True).start()

# -----------------------
# Routes
# -----------------------
@app.route("/")
def dashboard():
    summary = {}
    for url in get_urls():
        if STATUS_HISTORY[url]:
            last = STATUS_HISTORY[url][-1]
            summary[url] = last
        else:
            summary[url] = {"status": "Unknown", "response_time": None, "timestamp": "-"}
    return render_template("dashboard.html", status_history=STATUS_HISTORY, summary=summary)

@app.route("/add", methods=["GET", "POST"])
def add_url():
    if request.method == "POST":
        new_url = normalize_url(request.form.get("url", "").strip())
        if new_url and new_url not in STATUS_HISTORY:
            STATUS_HISTORY[new_url] = []
            save_data()
        return redirect(url_for("dashboard"))
    return render_template("add_url.html")

# -----------------------
# Main
# -----------------------
if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
