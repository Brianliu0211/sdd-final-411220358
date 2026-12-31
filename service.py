"""應用邏輯層：檢查輸入、套用預設值、決定訊息、計算平均與排序。

不寫 SQL，不 import groq，也不 import gradio。AI 函式 ask 由外面傳進來，才能換成假的 AI。
"""
from decimal import ROUND_HALF_UP, Decimal

import ai_client
import repository
from config import (
    DB_FILE,
    DEFAULT_RATING,
    DEFAULT_SENTIMENT,
    MAX_RATING,
    MAX_REVIEW_CHARS,
    MIN_RATING,
    POSITIVE,
    RESTAURANTS,
    SENTIMENTS,
)

NO_AVERAGE = "無"


def add_review(text, ask, db_file=DB_FILE):
    """檢查輸入 → 問 AI → 套用預設值 → 存進資料庫。一律回傳要顯示的訊息。"""
    review = (text or "").strip()
    if not review:
        return "請輸入評論內容。"
    if len(review) > MAX_REVIEW_CHARS:
        return f"評論太長，請在 {MAX_REVIEW_CHARS} 字以內。"
    try:
        result = ai_client.analyze(review, ask)
    except Exception:
        return "AI 暫時無法回應，請稍後再試。"

    restaurant = result["restaurant"]
    if restaurant not in RESTAURANTS:
        return "請說明是哪一間餐廳（例如：一餐、二餐、咖啡廳）。"
    rating = result["rating"]
    if rating is None or not MIN_RATING <= rating <= MAX_RATING:
        rating = DEFAULT_RATING
    sentiment = result["sentiment"]
    if sentiment not in SENTIMENTS:
        sentiment = DEFAULT_SENTIMENT

    number = repository.add_review(review, restaurant, rating, sentiment, db_file)
    return f"已收到第 {number} 則評論：{restaurant} {rating} 分（{sentiment}）。謝謝你的回饋！"


def round_average(rating_sum, count):
    """平均評分，四捨五入到小數第 1 位（內建 round 遇到 .5 會取偶數，所以用 Decimal）。"""
    return (Decimal(rating_sum) / count).quantize(Decimal("0.1"), rounding=ROUND_HALF_UP)


def restaurant_stats(db_file=DB_FILE):
    """每間餐廳一列：[餐廳, 評論數, 平均評分, 正面評論數]，已排序。

    平均高的在前 → 評論數多的在前 → 餐廳清單的順序；沒有評論的排最後。
    """
    totals = repository.restaurant_totals(POSITIVE, db_file)
    rated, unrated = [], []
    for name in RESTAURANTS:
        total = totals.get(name)
        if total:
            average = round_average(total["rating_sum"], total["count"])
            rated.append((name, total["count"], average, total["matched"]))
        else:
            unrated.append([name, 0, NO_AVERAGE, 0])
    rated.sort(key=lambda row: (-row[2], -row[1]))   # sort 會保留原順序，同分時就是清單順序
    return [[name, count, str(average), positive]
            for name, count, average, positive in rated] + unrated
