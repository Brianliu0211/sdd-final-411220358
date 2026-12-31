# AI 校園餐廳評論分析

用一句話寫下對校園餐廳的評論，系統會請 AI 判斷是哪一間餐廳、評分和情緒，存進資料庫，並統計每間餐廳的評論數、平均評分與正面評論數。

## 執行

1. `pip install -r requirements.txt`
2. 複製 `.env.example` 成 `.env`，填入自己的 Groq key（`.env` 不可以 commit）
3. `python app.py`，沒有 key 時用 `python app.py --fake`（用關鍵字判斷的假 AI）

評論存在 `reviews.db`（SQLite），第一次執行會自動建立。

## 測試

`python -m pytest -q`（使用假的 AI，不需要 key）。每個 pull request 都會由 GitHub Actions 自動執行，沒通過就不能 merge。

## 系統架構

| 檔案 | 職責 |
|---|---|
| `config.py` | 設定：餐廳與情緒清單、字數上限、模型名稱、資料庫檔名 |
| `ai_client.py` | AI 呼叫與解讀：讀取 API key、呼叫 Groq、把回覆整理成欄位；也提供假的 AI |
| `repository.py` | 資料：所有 SQL（建表、新增、各餐廳統計） |
| `service.py` | 應用邏輯：各種情況的檢查與訊息、預設值、平均取位、排序規則 |
| `app.py` | 介面：Gradio 畫面 |

依賴只往一個方向：介面 → 應用邏輯 → AI／資料 → 設定。AI 函式由介面層傳進應用邏輯，所以可以換成假的 AI，不需要 key 也能執行和測試。

## 統計規則

- 平均評分四捨五入到小數第 1 位，並用這個顯示的分數排序。
- 平均相同時評論數多的在前；再相同就依餐廳清單的順序；沒有評論的排最後。

## 線上示範（CD）

main 更新且測試通過後，自動部署到 https://brianliu0211.github.io/sdd-final-411220358/

靜態網頁在瀏覽器裡執行同一份 `config.py`、`ai_client.py`、`repository.py`、`service.py`，使用假的 AI，不需要 key；評論只存在該分頁，重新整理就會清空。

## 分工表

| 成員編號 | 姓名 | 學號 | GitHub 帳號 |
|---|---|---|---|
| 1（組長） | 劉柏岑 | 411220358 | Brianliu0211 |

> **單人完成說明**：第 11 組只有一人，由劉柏岑擔任組長，並依考卷規定代做成員 2、3、4 的工作（每項各一個 pull request）。
