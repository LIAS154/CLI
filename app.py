import time
import io
import gradio as gr
from PIL import Image
from playwright.sync_api import sync_playwright

playwright = sync_playwright().start()
# Render無料枠（512MB）向けに省メモリオプションを付与
browser = playwright.chromium.launch(
    headless=True,
    args=[
        "--no-sandbox",
        "--disable-dev-shm-usage",
        "--disable-gpu",
        "--single-process",
        "--no-zygote"
    ]
)
context = browser.new_context(viewport={"width": 1024, "height": 640})
page = context.new_page()
page.goto("https://google.com")

def get_screenshot():
    img_bytes = page.screenshot(type="jpeg", quality=70)
    return Image.open(io.BytesIO(img_bytes))

def navigate(url):
    if not url.startswith("http"):
        url = "https://" + url
    try:
        page.goto(url, timeout=15000)
    except Exception:
        pass
    return get_screenshot(), page.url

def click_at(evt: gr.SelectData):
    x, y = evt.index[0], evt.index[1]
    page.mouse.click(x, y)
    time.sleep(0.5)
    return get_screenshot(), page.url

def type_text(text, press_enter):
    if text:
        page.keyboard.type(text)
        if press_enter:
            page.keyboard.press("Enter")
            time.sleep(0.8)
    return get_screenshot(), page.url, ""

def reset_browser():
    global context, page
    context.close()
    context = browser.new_context(viewport={"width": 1024, "height": 640})
    page = context.new_page()
    page.goto("https://google.com")
    return get_screenshot(), page.url

with gr.Blocks(title="Isolated Browser") as demo:
    gr.Markdown("### 🛡️ 完全隔離クラウドブラウザ")
    with gr.Row():
        url_box = gr.Textbox(value="https://google.com", label="URL", scale=4)
        go_btn = gr.Button("移動", scale=1)
        reset_btn = gr.Button("🗑️ 履歴・Cookie完全消去", variant="stop", scale=2)
    
    screen = gr.Image(value=get_screenshot, label="ブラウザ画面（クリックで操作）", interactive=False)
    
    with gr.Row():
        text_input = gr.Textbox(placeholder="検索ワードや入力したい文字...", label="キーボード入力", scale=4)
        enter_chk = gr.Checkbox(value=True, label="Enterも押す", scale=1)
        send_btn = gr.Button("送信", scale=1)

    go_btn.click(navigate, inputs=[url_box], outputs=[screen, url_box])
    url_box.submit(navigate, inputs=[url_box], outputs=[screen, url_box])
    screen.select(click_at, outputs=[screen, url_box])
    send_btn.click(type_text, inputs=[text_input, enter_chk], outputs=[screen, url_box, text_input])
    text_input.submit(type_text, inputs=[text_input, enter_chk], outputs=[screen, url_box, text_input])
    reset_btn.click(reset_browser, outputs=[screen, url_box])

demo.launch()
