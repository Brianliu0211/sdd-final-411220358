"""資料層：所有 SQL 都在這裡。不放商業規則，也不呼叫 AI。"""
import sqlite3
from contextlib import closing

from config import DB_FILE

CREATE_TABLE = """
CREATE TABLE IF NOT EXISTS reviews (
    id         INTEGER PRIMARY KEY AUTOINCREMENT,
    content    TEXT    NOT NULL,
    restaurant TEXT    NOT NULL,
    rating     INTEGER NOT NULL,
    sentiment  TEXT    NOT NULL
)
"""


def _connect(db_file):
    connection = sqlite3.connect(db_file)
    connection.execute(CREATE_TABLE)
    return connection


def add_review(content, restaurant, rating, sentiment, db_file=DB_FILE):
    """新增一則評論，回傳自動編號。"""
    with closing(_connect(db_file)) as connection, connection:
        cursor = connection.execute(
            "INSERT INTO reviews (content, restaurant, rating, sentiment) VALUES (?, ?, ?, ?)",
            (content, restaurant, rating, sentiment),
        )
        return cursor.lastrowid


def restaurant_totals(sentiment, db_file=DB_FILE):
    """各餐廳的評論數、評分總和，以及情緒等於 sentiment 的評論數。沒有評論的餐廳不會出現。"""
    with closing(_connect(db_file)) as connection:
        rows = connection.execute(
            "SELECT restaurant, COUNT(*), SUM(rating), SUM(sentiment = ?) "
            "FROM reviews GROUP BY restaurant",
            (sentiment,),
        ).fetchall()
    return {name: {"count": count, "rating_sum": rating_sum, "matched": matched}
            for name, count, rating_sum, matched in rows}
