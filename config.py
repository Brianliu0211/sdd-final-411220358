"""設定：各層共用的固定值，不放任何邏輯。"""

APP_TITLE = "AI 校園餐廳評論分析"
MODEL = "openai/gpt-oss-20b"
DB_FILE = "reviews.db"

MAX_REVIEW_CHARS = 150
RESTAURANTS = ["一餐", "二餐", "咖啡廳", "三餐", "便利商店", "早餐店", "麵包坊"]
SENTIMENTS = ["正面", "中立", "負面"]
UNKNOWN = "未知"

MIN_RATING = 1
MAX_RATING = 5
DEFAULT_RATING = 3
DEFAULT_SENTIMENT = "中立"
POSITIVE = "正面"
