"""最簡單的測試：確認設定正確，讓 CI 有測試可以跑。"""
import config


def test_restaurants_are_complete_and_not_repeated():
    assert config.RESTAURANTS[:3] == ["一餐", "二餐", "咖啡廳"]
    assert len(set(config.RESTAURANTS)) == len(config.RESTAURANTS) == 7


def test_defaults_are_valid():
    assert config.MIN_RATING <= config.DEFAULT_RATING <= config.MAX_RATING
    assert config.DEFAULT_SENTIMENT in config.SENTIMENTS
