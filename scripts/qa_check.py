import functools
import http.server
import os
import shutil
import socketserver
import tempfile
import threading
import zipfile

from playwright.sync_api import sync_playwright

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
DIST_DIR = os.path.join(BASE_DIR, "dist")
ZIP_PATH = os.path.join(DIST_DIR, "Uniquesky_Presentation_Offline.zip")
QA_DIR = os.path.join(BASE_DIR, "qa_screenshots")

os.makedirs(QA_DIR, exist_ok=True)


def start_http_server(directory: str):
    handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory=directory)
    # Silence HTTP server logs
    handler.log_message = lambda *args, **kwargs: None
    httpd = socketserver.ThreadingTCPServer(("127.0.0.1", 0), handler)
    port = httpd.server_address[1]
    t = threading.Thread(target=httpd.serve_forever, daemon=True)
    t.start()
    return httpd, port


def run_deck_audit(page, url: str, capture_dir: str | None = None, is_offline: bool = False):
    console_errors = []
    page_errors = []
    page.on("console", lambda msg: console_errors.append(msg.text) if msg.type == "error" else None)
    page.on("pageerror", lambda err: page_errors.append(str(err)))

    page.goto(url, wait_until="load", timeout=30000)
    page.wait_for_timeout(500)

    count = page.evaluate("() => window.__DECK__ ? window.__DECK__.getCount() : 0")
    assert count > 0, "Deck failed to initialize (__DECK__.getCount() == 0)"

    # Verify offline button visibility
    offline_btn_visible = page.evaluate("""() => {
        const btn = document.querySelector('.online-only');
        if (!btn) return false;
        return window.getComputedStyle(btn).display !== 'none';
    }""")
    if is_offline:
        assert not offline_btn_visible, "Offline ZIP should hide .online-only button!"
    else:
        assert offline_btn_visible, "Online dist/index.html should show .online-only button!"

    issues = []
    for i in range(count):
        page.evaluate(f"() => window.__DECK__.goToSlide({i})")
        page.wait_for_timeout(150)

        check = page.evaluate(f"""() => {{
            const slide = document.querySelectorAll('.slide')[{i}];
            const imgs = Array.from(slide.querySelectorAll('img'));
            const broken = imgs
                .filter(img => !img.complete || img.naturalWidth === 0)
                .map(img => img.getAttribute('src'));
            return {{
                title: slide.getAttribute('data-title'),
                scrollHeight: slide.scrollHeight,
                clientHeight: slide.clientHeight,
                scrollWidth: slide.scrollWidth,
                clientWidth: slide.clientWidth,
                brokenImgs: broken,
                imgCount: imgs.length
            }};
        }}""")

        overflow_y = check["scrollHeight"] > check["clientHeight"] + 1
        overflow_x = check["scrollWidth"] > check["clientWidth"] + 1
        if check["brokenImgs"] or overflow_y or overflow_x:
            issues.append((i + 1, check))

        if capture_dir:
            shot_path = os.path.join(capture_dir, f"slide_{i + 1:02d}.png")
            page.screenshot(path=shot_path)

    return {
        "count": count,
        "console_errors": console_errors,
        "page_errors": page_errors,
        "issues": issues,
    }


def main():
    httpd, port = start_http_server(DIST_DIR)
    temp_dir = tempfile.mkdtemp(prefix="uniquesky_offline_qa_")
    try:
        with zipfile.ZipFile(ZIP_PATH, "r") as zf:
            zf.extractall(temp_dir)
        offline_index = os.path.join(temp_dir, "Uniquesky_Presentation", "index.html")
        assert os.path.exists(offline_index), f"Missing {offline_index} in offline ZIP!"
        offline_url = "file:///" + offline_index.replace("\\", "/")

        with sync_playwright() as p:
            browser = p.chromium.launch(headless=True)

            # 1. HTTP Server QA + 1920x1080 Screenshots
            ctx1 = browser.new_context(viewport={"width": 1920, "height": 1080})
            page1 = ctx1.new_page()
            http_res = run_deck_audit(
                page1,
                f"http://127.0.0.1:{port}/index.html",
                capture_dir=QA_DIR,
                is_offline=False,
            )
            ctx1.close()

            # 2. Verify 1280x720 proportional scaling (no flex-shrink clipping) & English toggle
            ctx_sm = browser.new_context(viewport={"width": 1280, "height": 720})
            page_sm = ctx_sm.new_page()
            page_sm.goto(f"http://127.0.0.1:{port}/index.html", wait_until="load", timeout=30000)
            page_sm.wait_for_timeout(300)
            rect = page_sm.evaluate("() => document.getElementById('deck-stage').getBoundingClientRect()")
            assert abs(rect["width"] - 1280) < 2 and abs(rect["height"] - 720) < 2, f"Scaling broken at 1280x720: {rect}"
            page_sm.evaluate("() => window.__DECK__.setLang('en')")
            page_sm.wait_for_timeout(200)
            en_title = page_sm.evaluate("() => document.querySelector('.slide.active h1').innerText")
            assert "Smart Vehicle" in en_title or "Solution Provider" in en_title, f"English switch failed: {en_title}"
            ctx_sm.close()

            # 3. Offline file:// QA
            ctx2 = browser.new_context(viewport={"width": 1920, "height": 1080})
            page2 = ctx2.new_page()
            file_res = run_deck_audit(
                page2,
                offline_url,
                capture_dir=None,
                is_offline=True,
            )
            ctx2.close()

            browser.close()

        print(f"=== HTTP QA ({http_res['count']} slides) ===")
        print(f"  Console errors: {len(http_res['console_errors'])}, Page errors: {len(http_res['page_errors'])}")
        for err in http_res["console_errors"] + http_res["page_errors"]:
            print("   ERR:", err)
        for num, info in http_res["issues"]:
            print(f"  [ISSUE] Slide {num:02d} ({info['title']}): H={info['scrollHeight']}/{info['clientHeight']} W={info['scrollWidth']}/{info['clientWidth']} broken={info['brokenImgs']}")

        print(f"\n=== OFFLINE file:// QA ({file_res['count']} slides) ===")
        print(f"  Console errors: {len(file_res['console_errors'])}, Page errors: {len(file_res['page_errors'])}")
        for err in file_res["console_errors"] + file_res["page_errors"]:
            print("   ERR:", err)
        for num, info in file_res["issues"]:
            print(f"  [ISSUE] Slide {num:02d} ({info['title']}): H={info['scrollHeight']}/{info['clientHeight']} W={info['scrollWidth']}/{info['clientWidth']} broken={info['brokenImgs']}")

        all_ok = (
            not http_res["console_errors"]
            and not http_res["page_errors"]
            and not http_res["issues"]
            and not file_res["console_errors"]
            and not file_res["page_errors"]
            and not file_res["issues"]
        )
        print("\nQA RESULT:", "PASS" if all_ok else "FAIL")
        if not all_ok:
            raise SystemExit(1)
    finally:
        httpd.shutdown()
        shutil.rmtree(temp_dir, ignore_errors=True)


if __name__ == "__main__":
    main()
