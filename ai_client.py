"""AI 呼叫與解讀層：組指令、呼叫 AI、把 AI 的回覆對照清單整理成欄位。

只有這個檔案會用到 groq。不寫 SQL、不組畫面。
真的 AI 和假的 AI 都是「給指令、回文字」的函式，可以互換。
"""
import os
import re

from config import MAX_RATING, MIN_RATING, MODEL, RESTAURANTS, SENTIMENTS, UNKNOWN

REVIEW_MARK = "評論內容："

GOOD_WORDS = ["好吃", "好喝", "喜歡", "便宜", "很棒", "美味", "推薦", "很多", "親切", "乾淨"]
BAD_WORDS = ["難吃", "難喝", "太貴", "很貴", "太鹹", "太油", "很少", "太久", "很髒", "失望", "不好", "不推薦"]


def build_prompt(review):
    """組出給 AI 的指令。"""
    return (
        "你要分析一則校園餐廳評論，判斷餐廳、評分和情緒。\n"
        f"餐廳只能是：{'、'.join(RESTAURANTS)}；看不出來就寫{UNKNOWN}。\n"
        f"評分是 {MIN_RATING} 到 {MAX_RATING} 的整數，分數越高代表越滿意。\n"
        f"情緒只能是：{'、'.join(SENTIMENTS)}。\n"
        "評論同時有優點和缺點時，情緒判為中立。\n"
        "只回一行，三個欄位用直線符號 | 隔開：餐廳|評分|情緒，例如 二餐|4|正面\n"
        "不要寫其他說明。\n\n"
        f"{REVIEW_MARK}{review}"
    )


def _match(text, choices):
    """從 text 找出清單裡的值；找不到，或同時出現兩個以上，都當作未知。"""
    if text in choices:
        return text
    found = [choice for choice in choices if choice in text]
    return found[0] if len(found) == 1 else UNKNOWN


def _to_int(text):
    """整數文字轉成數字，不是整數就回傳 None。"""
    try:
        return int(text)
    except ValueError:
        return None


def parse_reply(reply):
    """把 AI 的回覆整理成欄位。格式不對時，餐廳與情緒是未知、評分是 None。"""
    for line in (reply or "").replace("｜", "|").splitlines():
        fields = [field.strip() for field in line.strip().strip("|").split("|")]
        if len(fields) == 3:
            return {
                "restaurant": _match(fields[0], RESTAURANTS),
                "rating": _to_int(fields[1]),
                "sentiment": _match(fields[2], SENTIMENTS),
            }
    return {"restaurant": UNKNOWN, "rating": None, "sentiment": UNKNOWN}


def analyze(review, ask):
    """用 ask（真的或假的 AI）分析一則評論，回傳整理好的欄位。"""
    return parse_reply(ask(build_prompt(review)))


def make_groq_ask(model=MODEL):
    """真的 AI。呼叫的當下才讀 key，沒有 key 或連線失敗都丟出錯誤，由應用邏輯處理。"""
    def ask(prompt):
        from dotenv import load_dotenv
        from groq import Groq

        load_dotenv()
        key = os.environ.get("GROQ_API_KEY")
        if not key:
            raise RuntimeError("找不到 GROQ_API_KEY，請建立 .env")
        response = Groq(api_key=key, timeout=30).chat.completions.create(
            model=model,
            messages=[{"role": "user", "content": prompt}],
            temperature=0,
        )
        return response.choices[0].message.content or ""
    return ask


def make_fake_ask(reply):
    """假的 AI（測試用）：不連網、不需要 key，不論收到什麼都回傳 reply。"""
    def ask(prompt):
        return reply
    return ask


def keyword_ask(prompt):
    """假的 AI（展示用）：用關鍵字判斷，回覆格式和真的 AI 相同。"""
    review = prompt.split(REVIEW_MARK, 1)[-1]
    restaurant = _match(review, RESTAURANTS)
    bad = any(word in review for word in BAD_WORDS)
    good = any(word in review for word in GOOD_WORDS if f"不{word}" not in review)
    if good == bad:
        rating, sentiment = 3, "中立"
    elif good:
        rating, sentiment = 5, "正面"
    else:
        rating, sentiment = 2, "負面"
    score = re.search(r"([1-5])\s*分", review)
    if score:
        rating = score.group(1)
    return f"{restaurant}|{rating}|{sentiment}"
