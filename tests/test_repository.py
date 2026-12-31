"""成員 4：資料層的測試。使用暫存資料庫。"""
import repository


def test_empty_database_has_no_totals(tmp_path):
    assert repository.restaurant_totals("正面", tmp_path / "test.db") == {}


def test_number_increases_and_data_is_kept(tmp_path):
    db = tmp_path / "test.db"
    assert repository.add_review("好吃", "二餐", 5, "正面", db) == 1
    assert repository.add_review("普通", "二餐", 2, "負面", db) == 2
    assert repository.restaurant_totals("正面", db) == {
        "二餐": {"count": 2, "rating_sum": 7, "matched": 1}}


def test_content_with_quotes_is_saved_as_text(tmp_path):
    db = tmp_path / "test.db"
    text = "好吃'); DROP TABLE reviews; --"
    repository.add_review(text, "一餐", 4, "正面", db)
    assert repository.restaurant_totals("正面", db)["一餐"]["count"] == 1
