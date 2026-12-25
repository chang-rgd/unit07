# unit_07_exercise_1.py - 課堂練習 1：檢視 Oscar Winning Films 的 robots.txt 與 API params
# 來源：https://www.scrapethissite.com/pages/ajax-javascript/

from urllib.parse import parse_qs, urlparse

import requests

ROBOTS_URL = "https://www.scrapethissite.com/robots.txt"
API_URL = "https://www.scrapethissite.com/pages/ajax-javascript/"
HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) CourseBot/1.0 (A130E113 Unit07)"
}

# (1) 檢查 robots.txt
resp = requests.get(ROBOTS_URL, headers=HEADERS, timeout=10)
resp.raise_for_status()
print("=== robots.txt 原文 ===")
print(resp.text.strip())
disallows = [
    line.strip()
    for line in resp.text.splitlines()
    if line.strip().lower().startswith("disallow:")
]
print("\n明確標示禁止的項目：", disallows)

# (2) 驗證內部 API 網址與 params
api_resp = requests.get(API_URL, params={"ajax": "true", "year": 2015}, headers=HEADERS, timeout=10)
api_resp.raise_for_status()
parsed = urlparse(api_resp.url)
query_params = parse_qs(parsed.query)
print("\n=== API 驗證 ===")
print("Request URL：", api_resp.url)
print("Params keys：", list(query_params.keys()))
print("2015 筆數  ：", len(api_resp.json()))
print("第 1 筆資料：", api_resp.json()[0])
