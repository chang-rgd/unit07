# unit_07_exercise_2.py - 課堂練習 2：透過 API 爬取 2010~2015 奧斯卡獲獎影片清單並存成 oscar_films.csv
# 來源：https://www.scrapethissite.com/pages/ajax-javascript/

import logging
import sys
import time
from pathlib import Path

import pandas as pd
import requests

API_URL = "https://www.scrapethissite.com/pages/ajax-javascript/"
HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) CourseBot/1.0 (A130E113 Unit07)"
}
YEARS = range(2010, 2016)
BASE_DIR = Path(__file__).parent
CSV_PATH = BASE_DIR / "oscar_films.csv"
LOG_PATH = BASE_DIR / "unit_07_exercise_2.log"

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    handlers=[
        logging.FileHandler(LOG_PATH, encoding="utf-8"),
        logging.StreamHandler(),
    ],
)

all_films = []
for year in YEARS:
    try:
        resp = requests.get(
            API_URL,
            params={"ajax": "true", "year": year},
            headers=HEADERS,
            timeout=15,
        )
        resp.raise_for_status()
        data = resp.json()
    except (requests.RequestException, ValueError) as e:
        logging.error("%d 年請求或 JSON 解析失敗：%s", year, e)
        sys.exit(1)

    logging.info("%d 年：狀態碼 %s，取得 %d 部影片（%s）", year, resp.status_code, len(data), resp.url)
    for item in data:
        # 清理字串前後空白
        cleaned = {k: v.strip() if isinstance(v, str) else v for k, v in item.items()}
        all_films.append(cleaned)
    time.sleep(0.5)

df = pd.DataFrame(all_films)
df.to_csv(CSV_PATH, index=False, encoding="utf-8-sig")
logging.info("已存檔 %s：shape=%s，欄位=%s", CSV_PATH.name, df.shape, df.columns.tolist())
print(df.head(5).to_string(index=False))
