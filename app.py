from flask import Flask, render_template, request, redirect, url_for
import requests, threading, time, json, os

app = Flask(__name__)

INTERVAL = 4*60  # 4 นาที
RETRY_COUNT = 3
TIMEOUT = 10
DATA_FILE = "data.json"

# โหลด data เก่า
if os.path.exists(DATA_FILE):
    with open(DATA_FILE, "r") as f:
        STATUS_HISTORY = json.load(f)
else:
    STATUS_HISTORY = {}

# URLs monitor มาจาก keys ของ STATUS_HISTORY
def get_urls():
    return list(STATUS_HISTORY.keys())

def save_data():
    with open(DATA_FILE, "w") as f:
        json.dump(STATUS_HISTORY, f, indent=2)

def ping_url(url):
    status = "Fail"
    response_time = None
    for attempt in range(1, RETRY_COUNT+1):
        try:
            start = time.time()
            r = requests.get(url, timeout=TIMEOUT)
            response_time = round((time.time() - start)*1000)  # ms
            status = "UP" if r.status_code==200 else "Warning"
            break
        except:
            time.sleep(2)
    # บันทึก status
    if url not in STATUS_HISTORY:
        STATUS_HISTORY[url] = []
    STATUS_HISTORY[url].append({
        "timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
        "status": status,
        "response_time": response_time
    })
    # เก็บแค่ล่าสุด 500 records
    STATUS_HISTORY[url] = STATUS_HISTORY[url][-500:]
    save_data()

def monitor_loop():
    while True:
        for url in get_urls():
            ping_url(url)
        time.sleep(INTERVAL)

# start monitoring thread
threading.Thread(target=monitor_loop, daemon=True).start()

# หน้า dashboard
@app.route("/")
def dashboard():
    summary = {}
    for url in get_urls():
        if STATUS_HISTORY[url]:
            last = STATUS_HISTORY[url][-1]
            summary[url] = last
        else:
            summary[url] = {"status":"Unknown","response_time":None,"timestamp":"-"}
    return render_template("dashboard.html", status_history=STATUS_HISTORY, summary=summary)

# หน้าเพิ่ม URL ใหม่
@app.route("/add", methods=["GET", "POST"])
def add_url():
    if request.method == "POST":
        new_url = request.form.get("url")
        if new_url and new_url not in STATUS_HISTORY:
            STATUS_HISTORY[new_url] = []
            save_data()
        return redirect(url_for("dashboard"))
    return render_template("add_url.html")

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
