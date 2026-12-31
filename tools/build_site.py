"""CD：把系統做成可以放在 GitHub Pages 的靜態網頁，輸出到 _site/（不需要 key）。

網頁在瀏覽器裡執行同一份設定、AI 解讀、資料與應用邏輯程式，只有介面換成 HTML。
"""
import html
import json
import os
import pathlib
import shutil
import sys
import tempfile

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import service                                   # noqa: E402
from config import APP_TITLE, MAX_REVIEW_CHARS   # noqa: E402

FILES = ["config.py", "ai_client.py", "repository.py", "service.py"]


def build(out=ROOT / "_site"):
    out.mkdir(exist_ok=True)
    for name in FILES:
        shutil.copy(ROOT / name, out / name)
    with tempfile.TemporaryDirectory() as folder:
        stats = service.restaurant_stats(pathlib.Path(folder) / "empty.db")
    rows = "".join("<tr>" + "".join(f"<td>{html.escape(str(value))}</td>" for value in row) + "</tr>"
                   for row in stats)
    page = (ROOT / "tools" / "site_template.html").read_text(encoding="utf-8")
    for key, value in {
        "TITLE": html.escape(APP_TITLE),
        "MAX_CHARS": str(MAX_REVIEW_CHARS),
        "ROWS": rows,
        "FILES": json.dumps(FILES),
        "VERSION": os.environ.get("GITHUB_SHA", "local")[:7],
    }.items():
        page = page.replace("{{" + key + "}}", value)
    (out / "index.html").write_text(page, encoding="utf-8")


if __name__ == "__main__":
    build()
    print("已產生 _site/index.html")
