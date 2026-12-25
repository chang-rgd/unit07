# unit_07_exercise_3.py - 課堂練習 3：擷取臺北市 YouBike 2.0 即時資訊並寫入 SQLite (youbike.db / snapshots)
# 資料來源：臺北市政府開放資料（免費、免金鑰）
# API：https://tcgbusfs.blob.core.windows.net/dotapp/youbike/v2/youbike_immediate.json
# 預設設定：每 30 秒抓一次，共抓 3 分鐘（6 次快照）；可透過命令列參數調整測試：
#   python unit_07_exercise_3.py --interval 30 --runs 6

import argparse
import logging
import sqlite3
import sys
import time
from datetime import datetime
from pathlib import Path

import requests

API_URL = "https://tcgbusfs.blob.core.windows.net/dotapp/youbike/v2/youbike_immediate.json"
HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) CourseBot/1.0 (A130E113 Unit07)"
}
BASE_DIR = Path(__file__).parent
DB_PATH = BASE_DIR / "youbike.db"
LOG_PATH = BASE_DIR / "unit_07_exercise_3.log"

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    handlers=[
        logging.FileHandler(LOG_PATH, encoding="utf-8"),
        logging.StreamHandler(),
    ],
)


def init_db(db_path):
    conn = sqlite3.connect(db_path)
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS snapshots (
            fetched_at           TEXT NOT NULL,
            sno                  TEXT NOT NULL,
            sna                  TEXT,
            sarea                TEXT,
            ar                   TEXT,
            total                INTEGER,
            available_rent_bikes INTEGER,
            available_return_bikes INTEGER,
            latitude             REAL,
            longitude            REAL,
            act                  TEXT,
            srcUpdateTime        TEXT,
            updateTime           TEXT,
            PRIMARY KEY (fetched_at, sno)
        )
        """
    )
    conn.commit()
    return conn


def fetch_once():
    resp = requests.get(API_URL, headers=HEADERS, timeout=20)
    resp.raise_for_status()
    return resp.json()


def main():
    parser = argparse.ArgumentParser(description="臺北市 YouBike 2.0 即時資訊定時寫入 SQLite")
    parser.add_argument("--interval", type=int, default=30, help="每次抓取間隔秒數（預設 30）")
    parser.add_argument("--runs", type=int, default=6, help="抓取次數（預設 6 次，約 3 分鐘）")
    args = parser.parse_args()

    conn = init_db(DB_PATH)
    logging.info("開始擷取 YouBike 2.0 即時資訊（間隔 %d 秒，共 %d 次）", args.interval, args.runs)

    for i in range(1, args.runs + 1):
        fetched_at = datetime.now().isoformat(timespec="seconds")
        try:
            data = fetch_once()
        except (requests.RequestException, ValueError) as e:
            logging.error("第 %d/%d 次擷取失敗：%s", i, args.runs, e)
            if i < args.runs:
                time.sleep(args.interval)
            continue

        rows = [
            (
                fetched_at,
                str(item.get("sno", "")),
                item.get("sna"),
                item.get("sarea"),
                item.get("ar"),
                item.get("Quantity", item.get("total")),
                item.get("available_rent_bikes"),
                item.get("available_return_bikes"),
                item.get("latitude"),
                item.get("longitude"),
                str(item.get("act", "")),
                item.get("srcUpdateTime"),
                item.get("updateTime"),
            )
            for item in data
        ]
        cur = conn.executemany(
            """
            INSERT OR IGNORE INTO snapshots VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            rows,
        )
        conn.commit()
        logging.info("第 %d/%d 次（%s）：API %d 站，寫入 %d 筆", i, args.runs, fetched_at, len(data), cur.rowcount)

        if i < args.runs:
            time.sleep(args.interval)

    total_rows, total_snapshots, total_stations = conn.execute(
        "SELECT COUNT(*), COUNT(DISTINCT fetched_at), COUNT(DISTINCT sno) FROM snapshots"
    ).fetchone()
    logging.info("完成！資料庫共有 %d 筆快照（%d 個時間點，%d 個站點）", total_rows, total_snapshots, total_stations)
    conn.close()


if __name__ == "__main__":
    main()
