"""成員 3：AI 呼叫與解讀層的測試。不連網，也不需要真的 key。"""
import pytest

from ai_client import analyze, build_prompt, keyword_ask, make_fake_ask, make_groq_ask, parse_reply
from config import RESTAURANTS, SENTIMENTS

UNKNOWN_RESULT = {"restaurant": "未知", "rating": None, "sentiment": "未知"}


@pytest.mark.parametrize("reply, expected", [
    ("二餐|4|正面", {"restaurant": "二餐", "rating": 4, "sentiment": "正面"}),
    ("  咖啡廳 ｜ 2 ｜ 負面 ", {"restaurant": "咖啡廳", "rating": 2, "sentiment": "負面"}),
    ("分析如下：\n一餐|很高|普通", {"restaurant": "一餐", "rating": None, "sentiment": "未知"}),
    ("一餐和二餐|4|正面", {"restaurant": "未知", "rating": 4, "sentiment": "正面"}),
    ("你好", UNKNOWN_RESULT),
    ("", UNKNOWN_RESULT),
    (None, UNKNOWN_RESULT),
])
def test_parse_reply(reply, expected):
    assert parse_reply(reply) == expected


def test_prompt_contains_lists_rule_and_review():
    prompt = build_prompt("二餐很好吃")
    assert all(text in prompt for text in [*RESTAURANTS, *SENTIMENTS, "二餐很好吃"])
    assert "評論同時有優點和缺點時，情緒判為中立" in prompt


def test_analyze_uses_given_ask():
    assert analyze("評論", make_fake_ask("三餐|5|正面"))["restaurant"] == "三餐"


@pytest.mark.parametrize("review, reply", [
    ("二餐的咖哩飯很好吃，份量也很多", "二餐|5|正面"),
    ("早餐店的蛋餅不好吃", "早餐店|2|負面"),
    ("咖啡廳好喝但太貴", "咖啡廳|3|中立"),
    ("今天天氣很好", "未知|3|中立"),
])
def test_keyword_ask_for_demo(review, reply):
    assert keyword_ask(build_prompt(review)) == reply


def test_missing_key_raises_clear_error(monkeypatch):
    monkeypatch.setenv("GROQ_API_KEY", "")
    with pytest.raises(RuntimeError, match="GROQ_API_KEY"):
        make_groq_ask()("你好")
