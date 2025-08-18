import requests
import time

# รายชื่อ URL ของ Render Proxy
RENDER_URLS = [
    "https://travel-2975.onrender.com",
    "https://pricebtceth.onrender.com",
    "https://expensepro-1.onrender.com",
    "https://uptime-dashboard-746l.onrender.com",
    "https://pos-rrim.onrender.com/",
    "https://expensepro-wabu.onrender.com"
]

# เวลา interval (วินาที) - แนะนำ 4–5 นาที
INTERVAL = 4 * 60  # 4 นาที

while True:
    for url in RENDER_URLS:
        try:
            r = requests.get(url, timeout=10)
            print(f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] Pinged {url}, status: {r.status_code}")
        except Exception as e:
            print(f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] Error pinging {url}: {e}")
    time.sleep(INTERVAL)
