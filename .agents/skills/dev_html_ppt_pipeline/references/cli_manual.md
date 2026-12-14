# 網站轉全螢幕 HTML 簡報管線與實戰避坑指南

## 1. 目錄與資料流架構
- `scripts/crawl_site.py` ➔ `crawl_data/site_content.json`、`design_tokens.json`、`ref_screenshots/`、`src/assets/`
- `src/slides/slide_XX_*.html`（逐頁獨立開發）＋ `src/theme.css` ＋ `src/i18n_en.js` ＋ `src/engine.js`
- `scripts/build.py` ➔
  - `dist/index.html`（零外部 CDN，僅引用 `./assets/` 與 R2 外鏈影片）
  - `dist/assets/`（僅複製實際被引用的圖片，壓縮總體積）
  - `dist/Uniquesky_Presentation_Offline.zip`（內含 `Uniquesky_Presentation/index.html` + `assets/`，自動透過 `body.is-offline` 隱藏線上專用「下載離線版」按鈕）
- `scripts/qa_check.py` ➔ 驗證 `http://`、`file://`、`1280×720` 等比縮放、英文切換與 `qa_screenshots/slide_01..16.png`

## 2. 關鍵實戰避坑規則 (Lessons Learned)
1. **Flexbox 壓縮裁切陷阱**：`#deck-stage` 固定 `1920px × 1080px` 不可置於預設 `flex-shrink: 1` 容器內，必須使用 `position: absolute; left: 50%; top: 50%; transform: translate(-50%, -50%) scale(...)` 置中縮放。
2. **字級與卡片留白比例**：1440px 網頁 `16px` 正文移入 1920×1080 簡報須放大至 `20px`，標題 `26–44px`；嚴禁在少字卡片內用 `flex: 1` ＋ `justify-content: space-between` 拉出底部死白。
3. **白底 vs 深底圖片混用**：智慧模組從 Hero 頁抓的 `*-hero-transparent.png` 含白色尺寸數字，在淺底卡片會隱形為 `x mm`；產品列表白底卡片一律使用 `*_usky-product-*.webp`。
4. **雙語切換零依賴實作**：透過 `src/i18n_en.js` 的 `window.__ZH_TO_EN__` 字典與 `TreeWalker` 雙向替換，不依賴外部翻譯 API 或 `fetch()`。
5. **大影片託管原則**：超過 25 MiB 的 16:9 介紹影片（如 30.1 MB `.mp4`）不上傳 GitHub / Cloudflare Pages，一律以 ASCII 檔名上傳至 Cloudflare R2（使用公開網域 `https://pic.teaforia.in/...`），首頁點擊 Logo 觸發全螢幕 `#video-modal` 遮罩播放，播完自動退回。
