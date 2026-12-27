import requests, json, os
from urllib.parse import urljoin
from bs4 import BeautifulSoup

URL = "https://cfc.scenecinemas.com/home"
TOKEN = os.environ["TOKEN"]
CHAT_ID = os.environ["CHAT_ID"]
FILE = "seen.json"

headers = {
    "User-Agent": "Mozilla/5.0 (iPhone; CPU iPhone OS 17_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.0 Mobile/15E148 Safari/604.1"
}

res = requests.get(URL, timeout=20, headers=headers)
html = res.text
soup = BeautifulSoup(html, "html.parser")

print("طول الصفحة:", len(html))

# بحث أوسع عن أي رابط يشبه فيلم أو تفاصيل
movies = {}
for a in soup.select("a[href]"):
    href = a.get("href", "").strip()
    if any(k in href.lower() for k in ["movie", "film", "detail", "watch"]):
        full_url = urljoin(URL, href)
        name = (a.get("title") or a.get_text(" ", strip=True) or "").strip()
        if full_url != URL and len(name) >= 2:
            movies[full_url] = name

print("لقيت", len(movies), "فيلم")
for u, n in list(movies.items())[:5]:
    print("-", n, "->", u)

# تحميل ما تم رؤيته سابقاً
if os.path.exists(FILE):
    try:
        with open(FILE, "r", encoding="utf-8") as f:
            seen = json.load(f)
        if not isinstance(seen, list):
            seen = []
    except Exception:
        seen = []
else:
    seen = []

seen_set = set(seen)
new_items = [(u, n) for u, n in movies.items() if u not in seen_set]

def send_telegram(text):
    api_url = f"https://api.telegram.org/bot{TOKEN}/sendMessage"
    requests.post(api_url, data={"chat_id": CHAT_ID, "text": text, "disable_web_page_preview": False}, timeout=20)

# في أول تشغيل (إذا كان seen.json فارغاً) نرسل عينة حتى تتأكد أن البوت يعمل ثم نحفظ الكل
if not seen and movies:
    sample = list(movies.items())[:5]
    msg = "🎬 تم تشغيل البوت بنجاح! عينة من الأفلام:\n\n" + "\n".join(f"• {n}\n{u}" for u, n in sample)
    send_telegram(msg[:4000])
    seen = list(movies.keys())
elif new_items:
    for u, n in new_items[:10]:
        send_telegram(f"🎬 فيلم جديد:\n{n}\n{u}")
    seen = list(seen_set.union(movies.keys()))

with open(FILE, "w", encoding="utf-8") as f:
    json.dump(seen, f, ensure_ascii=False, indent=2) 
    if any(bad in full_url.lower() for bad in ["play.google.com", "apps.apple.com"]):
    continue
