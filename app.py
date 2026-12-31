"""介面層：只負責畫面，把輸入交給應用邏輯，再把結果顯示出來。

執行：python app.py　　沒有 key 時用假的 AI：python app.py --fake
"""
import sys

import gradio as gr

import service
from ai_client import keyword_ask, make_groq_ask
from config import APP_TITLE, MAX_REVIEW_CHARS

HEADERS = ["餐廳", "評論數", "平均評分", "正面評論數"]

ask = keyword_ask if "--fake" in sys.argv else make_groq_ask()


def on_submit(text):
    """送出評論後，同時更新訊息和統計表。"""
    return service.add_review(text, ask), service.restaurant_stats()


with gr.Blocks(title=APP_TITLE) as demo:
    gr.Markdown("使用說明：用一句話寫下餐廳名稱和用餐感想，按「送出評論」，下方統計會自動更新。")
    gr.Markdown(f"# {APP_TITLE}")

    gr.Markdown("## 新增評論")
    review_box = gr.Textbox(label=f"評論內容（{MAX_REVIEW_CHARS} 字以內）", lines=3,
                            placeholder="例如：二餐的咖哩飯很好吃，份量也很多")
    submit_button = gr.Button("送出評論", variant="primary")
    message_box = gr.Textbox(label="處理結果", interactive=False)

    gr.Markdown("## 餐廳統計")
    stats_table = gr.Dataframe(headers=HEADERS, interactive=False)
    refresh_button = gr.Button("重新整理統計")

    submit_button.click(on_submit, inputs=review_box, outputs=[message_box, stats_table])
    refresh_button.click(service.restaurant_stats, outputs=stats_table)
    demo.load(service.restaurant_stats, outputs=stats_table)

if __name__ == "__main__":
    demo.launch()
