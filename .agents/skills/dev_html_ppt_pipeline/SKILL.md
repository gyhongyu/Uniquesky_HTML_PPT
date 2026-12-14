---
name: dev_html_ppt_pipeline
description: 天唯官網重構為全螢幕 HTML 簡報管線總管：涵蓋全站爬取、DOM Token 提取、分頁開發、單檔與離線 ZIP 打包及雙環境 QA 驗收。嚴禁用於未經授權之公網推播。
---

# Dev HTML PPT Pipeline (網站轉全螢幕簡報開發管線)

> [!IMPORTANT]
> **【核心職責與一票否決硬鎖】**
> - 本技能為專案級開發維護技能，記錄如何將企業官網（`unique-sky.com.tw/zh/`）無損復刻為 1920×1080 雙語互動 HTML 簡報系統。
> - 🔴 **一票否決**：
>   1. 嚴禁使用 `fetch()` 讀取本地 JSON 或 ES Module，確保雙擊離線 `file://` 零 CORS 報錯。
>   2. 嚴禁直接沿用網頁 `16px` 字級至 1920×1080 畫布（須按 `1920÷1440 = 1.333×` 比例放大），且 `#deck-stage` 須採絕對定位置中（嚴禁 Flexbox 壓縮裁切）。

---

## 🚀 管線指令導航

| 階段 | 核心腳本 | 職責說明 |
| :--- | :--- | :--- |
| **1. 爬取與樣式提取** | `py scripts/crawl_site.py` | 爬取 `/zh/` 頁面、擷取 `getComputedStyle`、Pillow 壓縮優化圖片至 `src/assets/`、產出官網截圖 |
| **2. 單檔與離線打包** | `py scripts/build.py` | 合併 `src/slides/*.html` + `theme.css` + `i18n_en.js` + `engine.js` 為 `dist/index.html` 與離線 ZIP |
| **3. 雙環境全自動 QA** | `py scripts/qa_check.py` | 本機 `ThreadingTCPServer` + 離線 `file://` + `1280×720` 縮放 + 英文切換 + 1920×1080 截圖與溢出檢查 |

---

## 🧭 深入指南索引 (按需讀取)

| 任務情境 | 查閱檔案 |
| :--- | :--- |
| 需查閱完整管線架構、版面規範與實戰避坑守則 | [references/cli_manual.md](references/cli_manual.md) |
