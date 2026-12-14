import glob
import os
import re
import shutil
import zipfile

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
SRC_DIR = os.path.join(BASE_DIR, "src")
SLIDES_DIR = os.path.join(SRC_DIR, "slides")
ASSETS_SRC = os.path.join(SRC_DIR, "assets")
DIST_DIR = os.path.join(BASE_DIR, "dist")
DIST_ASSETS = os.path.join(DIST_DIR, "assets")
ZIP_PATH = os.path.join(DIST_DIR, "Uniquesky_Presentation_Offline.zip")


def build_html(slides_html: str, css_text: str, js_text: str, is_offline: bool) -> str:
    body_cls = ' class="is-offline"' if is_offline else ""
    return f"""<!DOCTYPE html>
<html lang="zh-Hant">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>天唯智能科技（Uniquesky）— 智慧汽機車端到雲解決方案簡報</title>
  <style>
{css_text}
  </style>
</head>
<body{body_cls}>
  <div id="deck-viewport">
    <main id="deck-stage">
{slides_html}
    </main>
  </div>

  <!-- Fullscreen 16:9 Video Modal (Hidden trigger: Slide 01 Logo) -->
  <div id="video-modal" aria-hidden="true">
    <button type="button" id="video-modal-close" title="關閉影片 (ESC)">✕ 關閉 (ESC)</button>
    <video id="video-player" controls playsinline preload="metadata" src="https://pic.teaforia.in/sites/uniquesky/202612/uniquesky_sip_promo_f2de5a71.mp4"></video>
  </div>

  <!-- Chapter Jump Drawer -->
  <div id="chapter-drawer" aria-label="簡報章節目錄">
    <div class="drawer-header">
      <span>簡報章節目錄（點選快速跳轉）</span>
      <span style="font-size:13px; color:#94a3b8;">ESC 關閉｜F 全螢幕</span>
    </div>
    <div class="drawer-grid" id="drawer-grid"></div>
  </div>

  <!-- Auto-Hiding Bottom Control Bar -->
  <div id="deck-hover-zone">
    <nav id="deck-controls" aria-label="簡報控制列">
      <button type="button" class="ctrl-btn" id="btn-prev" title="上一頁 (←)">◀ 上一頁</button>
      <span class="ctrl-counter" id="ctrl-counter">01 / 16</span>
      <button type="button" class="ctrl-btn" id="btn-next" title="下一頁 (→ / Space)">下一頁 ▶</button>
      <button type="button" class="ctrl-btn" id="btn-chapters" title="章節目錄">☰ 目錄</button>
      <button type="button" class="ctrl-btn" id="btn-fullscreen" title="全螢幕切換 (F)">⛶ 全螢幕</button>
      <button type="button" class="ctrl-btn" id="btn-print" title="匯出 / 列印 PDF (Ctrl+P)">🖨 列印 PDF</button>
      <a class="ctrl-btn ctrl-btn--accent online-only" href="./Uniquesky_Presentation_Offline.zip" download="Uniquesky_Presentation_Offline.zip" title="下載離線可獨立播放壓縮包">⬇ 下載離線版</a>
    </nav>
  </div>

  <script>
{js_text}
  </script>
</body>
</html>
"""


def main():
    slide_files = sorted(glob.glob(os.path.join(SLIDES_DIR, "slide_*.html")))
    if not slide_files:
        raise RuntimeError(f"No slides found in {SLIDES_DIR}")

    with open(os.path.join(SRC_DIR, "theme.css"), "r", encoding="utf-8") as f:
        css_text = f.read()
    with open(os.path.join(SRC_DIR, "i18n_en.js"), "r", encoding="utf-8") as f:
        i18n_text = f.read()
    with open(os.path.join(SRC_DIR, "engine.js"), "r", encoding="utf-8") as f:
        js_text = i18n_text + "\n" + f.read()

    slides_chunks = []
    for sf in slide_files:
        with open(sf, "r", encoding="utf-8") as f:
            slides_chunks.append(f.read().strip())
    slides_html = "\n\n".join(slides_chunks)

    # Collect referenced assets from slides_html
    referenced = sorted(set(re.findall(r"\./assets/([A-Za-z0-9_.\-]+)", slides_html)))
    missing = [name for name in referenced if not os.path.exists(os.path.join(ASSETS_SRC, name))]
    if missing:
        raise FileNotFoundError(f"Missing referenced assets in src/assets/: {missing}")

    # Rebuild dist/assets cleanly
    os.makedirs(DIST_DIR, exist_ok=True)
    if os.path.exists(DIST_ASSETS):
        shutil.rmtree(DIST_ASSETS)
    os.makedirs(DIST_ASSETS, exist_ok=True)

    for name in referenced:
        shutil.copy2(os.path.join(ASSETS_SRC, name), os.path.join(DIST_ASSETS, name))

    # Write online dist/index.html
    online_html = build_html(slides_html, css_text, js_text, is_offline=False)
    dist_index = os.path.join(DIST_DIR, "index.html")
    with open(dist_index, "w", encoding="utf-8") as f:
        f.write(online_html)

    # Build Offline ZIP (Uniquesky_Presentation/index.html + assets/)
    offline_html = build_html(slides_html, css_text, js_text, is_offline=True)
    with zipfile.ZipFile(ZIP_PATH, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=6) as zf:
        zf.writestr("Uniquesky_Presentation/index.html", offline_html.encode("utf-8"))
        for name in referenced:
            src_file = os.path.join(DIST_ASSETS, name)
            zf.write(src_file, arcname=f"Uniquesky_Presentation/assets/{name}")

    zip_mb = os.path.getsize(ZIP_PATH) / (1024 * 1024)
    print(f"[BUILD OK] {len(slide_files)} slides merged -> {dist_index}")
    print(f"[ASSETS]   {len(referenced)} referenced images copied -> {DIST_ASSETS}")
    print(f"[OFFLINE]  {ZIP_PATH} ({zip_mb:.2f} MB)")


if __name__ == "__main__":
    main()
