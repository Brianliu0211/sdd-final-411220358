"""成員 1：介面層的測試。送出評論後，畫面要同時得到訊息和更新後的統計。"""
import app
from ai_client import make_fake_ask


def test_submit_returns_message_and_updated_stats(monkeypatch, tmp_path):
    monkeypatch.chdir(tmp_path)   # 資料庫建在暫存資料夾，不影響真正的資料
    monkeypatch.setattr(app, "ask", make_fake_ask("二餐|4|正面"))
    message, stats = app.on_submit("二餐的咖哩飯很好吃")
    assert message.startswith("已收到第 1 則評論：二餐 4 分（正面）。")
    assert stats[0] == ["二餐", 1, "4.0", 1]


def test_blank_review_only_shows_message(monkeypatch, tmp_path):
    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr(app, "ask", make_fake_ask("二餐|4|正面"))
    message, stats = app.on_submit("   ")
    assert message == "請輸入評論內容。"
    assert all(row[1] == 0 for row in stats)
