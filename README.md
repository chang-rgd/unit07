# Unit 07：API 資料擷取

崑山科技大學資訊工程學系 第115學年度 第1學期｜Python 爬蟲實務應用

## 練習清單
- **課堂練習 1**（`unit_07_exercise_1.py`）：檢視 Oscar Winning Films 的 `robots.txt`（`Disallow: /lessons/`、`/faq/`）與 API 參數（`ajax`、`year`）
- **課堂練習 2**（`unit_07_exercise_2.py`）：透過 API 爬取 2010~2015 奧斯卡獲獎影片清單並存成 `oscar_films.csv`
- **課堂練習 3**（`unit_07_exercise_3.py`）：定時擷取臺北市 YouBike 2.0 即時資訊（免費、免金鑰），預設每 30 秒一次、共 3 分鐘（6 次），寫入 SQLite `youbike.db` 的 `snapshots` 資料表
  ```bash
  python unit_07_exercise_3.py --interval 30 --runs 6
  ```
