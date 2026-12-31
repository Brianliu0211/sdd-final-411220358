"""成員 2：應用邏輯層的測試。涵蓋題目列出的每一種訊息、預設值與統計排序。"""
import pytest

import repository
import service
from ai_client import make_fake_ask
from config import MAX_REVIEW_CHARS, RESTAURANTS

GOOD = make_fake_ask("二餐|4|正面")
ASK_RESTAURANT = "請說明是哪一間餐廳（例如：一餐、二餐、咖啡廳）。"


@pytest.fixture
def db(tmp_path):
    return tmp_path / "test.db"


def broken_ask(prompt):
    raise ConnectionError("網路斷線")


@pytest.mark.parametrize("text, ask, message", [
    ("", GOOD, "請輸入評論內容。"),
    (" \n ", GOOD, "請輸入評論內容。"),
    (None, GOOD, "請輸入評論內容。"),
    ("字" * (MAX_REVIEW_CHARS + 1), GOOD, "評論太長，請在 150 字以內。"),
    ("好吃", broken_ask, "AI 暫時無法回應，請稍後再試。"),
    ("好吃", make_fake_ask("未知|4|正面"), ASK_RESTAURANT),
    ("好吃", make_fake_ask("你好"), ASK_RESTAURANT),
])
def test_rejected_review_is_not_saved(db, text, ask, message):
    assert service.add_review(text, ask, db) == message
    assert all(row[1] == 0 for row in service.restaurant_stats(db))


def test_success_message_at_exact_limit(db):
    message = service.add_review("字" * MAX_REVIEW_CHARS, GOOD, db)
    assert message == "已收到第 1 則評論：二餐 4 分（正面）。謝謝你的回饋！"


@pytest.mark.parametrize("reply, expected", [
    ("二餐|0|正面", "二餐 3 分（正面）"),
    ("二餐|6|正面", "二餐 3 分（正面）"),
    ("二餐|4.5|正面", "二餐 3 分（正面）"),
    ("二餐|很高|負面", "二餐 3 分（負面）"),
    ("二餐|5|開心", "二餐 5 分（中立）"),
])
def test_default_rating_and_sentiment(db, reply, expected):
    assert expected in service.add_review("評論", make_fake_ask(reply), db)


def test_average_is_rounded_half_up():
    assert str(service.round_average(17, 4)) == "4.3"    # 4.25
    assert str(service.round_average(13, 3)) == "4.3"    # 4.333…


def test_stats_order_and_restaurants_without_reviews(db):
    for name, ratings in {"一餐": [4], "咖啡廳": [4, 4], "二餐": [4], "麵包坊": [5]}.items():
        for rating in ratings:
            repository.add_review("評論", name, rating, "正面", db)
    stats = service.restaurant_stats(db)
    assert [row[0] for row in stats[:4]] == ["麵包坊", "咖啡廳", "一餐", "二餐"]
    assert stats[4:] == [[name, 0, "無", 0] for name in RESTAURANTS
                         if name in ("三餐", "便利商店", "早餐店")]
