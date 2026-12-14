# 天唯智能科技（Uniquesky）全螢幕 HTML 簡報重構規劃與內容缺口審查報告

> **狀態：** Phase 1 完成（待確認閘門）  
> **事實來源：** `https://unique-sky.com.tw/zh/` 全站實地爬取（共 75 頁、181 張最佳化圖片）  
> **參考比對：** `./Quectel_GNSS_产品及方案介绍_V5.5(1).pptx`（97 頁，僅萃取結構與維度，嚴格隔離品牌、型號、未載明認證與數據）

---

## 區塊 A — 官網視覺 Token 摘要（實測 `getComputedStyle` 提取）

本簡報系統將 **100% 鎖定天唯官網現有視覺識別系統**，對應儲存於 `crawl_data/design_tokens.json` 與 `crawl_data/ref_screenshots/`：

| 視覺元素 | 官網實測值（`getComputedStyle` / 截圖基準） | 簡報 CSS Variable 規劃 (`src/theme.css`) |
| :--- | :--- | :--- |
| **頁面主背景** | `#ffffff`（白色卡片區）／ `#f5f7fa`（淺灰藍區塊底色） | `--bg-page: #f5f7fa;` `--bg-surface: #ffffff;` |
| **Hero / 深色區塊底色** | `#031936` ～ `#0a2240`（深海軍藍科技漸層底） | `--bg-navy-deep: #031936;` `--bg-navy-card: #082447;` |
| **主色（Primary / CTA）** | `#0099bd` / `#06b7b3`（青藍 / 湖水青按鈕與高亮） | `--color-primary: #0099bd;` `--color-accent: #06b7b3;` |
| **深藍輔助色** | `#13213b`（H2 標題）、`#0b2e63`（H3 標題）、`#203352`（導航列文字） | `--color-navy-text: #13213b;` `--color-navy-sub: #0b2e63;` |
| **內文文字色** | `#1e1e1e`（深灰黑內文）、`#475569`（次要說明文字） | `--text-main: #1e1e1e;` `--text-muted: #475569;` |
| **字體族（Font Family）** | `"Inter", "Noto Sans TC", "Microsoft JhengHei", system-ui, sans-serif` | `--font-sans: "Inter", "Noto Sans TC", "Microsoft JhengHei", "PingFang TC", sans-serif;` |
| **標題字級比例** | H1 `54px–56px`、H2 `34px`、H3 `19px–20px`、Body `16px` | 針對 `1920x1080` 投影微調可讀性（H1 `56px`、H2 `36px`、Body `18px`） |
| **圓角與卡片陰影** | 卡片/按鈕 `border-radius: 8px`；卡片 `box-shadow: 0 16px 45px rgba(20, 45, 82, 0.12)`；主按鈕 `box-shadow: 0 14px 35px rgba(6, 183, 179, 0.25)` | 完全沿用 `8px` 圓角與同組 `rgba(20, 45, 82, 0.12)` 柔和陰影 |
| **Logo 資產** | 淺底版：`logo_us-svg-opt1.png`；深底版：`home-zh_usky-opt-v16-unique-dark-bg-logo-300x100.webp` | 依頁面深淺背景自動搭配對應 Logo |

---

## 區塊 B — 簡報逐頁大綱（共 16 頁，符合 12～18 頁目標）

嚴格落實「**一圖多型號規格對照表／互動切換標籤**」原則，將 75 頁官網產品與方案濃縮為 16 頁高密度簡報：

| 頁碼 | 檔案名稱 | 簡報頁面標題 | 官網來源 URL | 配置圖片檔名 (`src/assets/`) | 合併呈現與版面策略 |
| :---: | :--- | :--- | :--- | :--- | :--- |
| **01** | `slide_01_cover.html` | 智慧汽機車 端到雲 解決方案商 | `/zh/home-zh/` | `home-zh_usky-opt-v16-unique-dark-bg-logo-300x100.webp`<br>`logo_usky-opt-v16-main-hero-scooter-callouts-v1-1536x640.webp` | 深海軍藍 Hero 封面，左側主標題與四大能力標籤，右側電動機車端到雲架構主視覺圖 |
| **02** | `slide_02_company_overview.html` | 關於天唯：端到雲整合核心能力 | `/zh/about-us-zh/`<br>`/zh/home-zh/` | `about-us-zh_usky-opt-v16-about-hero-building.webp`<br>`about-us-zh_usky-opt-v16-about-front-desk-768x465.webp` | 左側公司定位與四大服務（設計開發、自有製造、端雲整合、OEM/ODM），右側企業大樓實景與研發製造一條龍 5 階段流程 |
| **03** | `slide_03_product_portfolio.html` | 四大硬體產品體系總覽 | `/zh/products-zh/` | `home-zh_modules-white-300x169.jpg`<br>`home-zh_usky-opt-v16-product-tft-1-transparent-300x225.webp`<br>`dashcam-zh_product-dvr-2-1536x744.png`<br>`telematics-box-dtu-zh_8391-tbox-transparent-300x254.png` | 4 欄白底圓角卡片矩陣，完整對應官網「四大產品入口」（智慧模組 / TFT 智慧儀表 / 行車記錄器 DVR / TBOX・DTU・追蹤器） |
| **04** | `slide_04_modules_gnss_sip.html` | 智慧模組（一）：SIP 與高效能 GNSS 定位系列 | `/zh/products-zh/smart-modules-zh/` 及各子頁 | `usb5027-sip-zh_usb5027-sip-hero-transparent.png`<br>`ut727s-zh_ut727s-hero-transparent.png` | **【一圖多型號】** 左側展示 SIP / 高性能 GNSS 代表圖，右側規格對照表整合 **7 款型號**：`USB5027-SIP`、`USG2311-SIP`、`USB5327-SIP`、`UT727S`、`UT101D`、`UT365D`、`UO722D` |
| **05** | `slide_05_modules_timing_iot.html` | 智慧模組（二）：高精度授時、IoT 與電池定位系列 | `/zh/products-zh/smart-modules-zh/` 及各子頁 | `uo-365t-zh_uo-365t-hero-transparent.png`<br>`us606d_usky-product-us606d.webp`<br>`eg915x-zh_eg915x-hero-transparent.png`<br>`ub118_usky-product-ub118.webp` | **【一圖多型號＋互動標籤切換】** 支援頁內切換 3 組子頁籤：<br>1. **高精度授時**（`UO-365T`、`UT365T`、`UO-722T`、`UT365S`、`UT101S`、`UT365PS`）<br>2. **IoT 與電池定位**（`US606D`、`US908`、`US909`、`UT501S-NB`、`EG915X`、`US899`、`US8581`）<br>3. **開發板與 G-Mouse**（`EVB908`、`EVB606A`、`EVB727S`、`UB118`、`UB288`） |
| **06** | `slide_06_instrument_cluster.html` | TFT 智慧儀表 Instrument Cluster 系列 | `/zh/products-zh/instrument-cluster-zh/` 及 3 子頁 | `instrument-cluster-5inch-zh_instrument-cluster-5inch-hero-transparent.png`<br>`instrument-cluster-circular-zh_instrument-cluster-circular-hero-transparent.png`<br>`instrument-cluster-zh_7-cluster-IMG_4357-white-bg.jpg` | **【一圖多型號】** 支援點選切換 3 款儀表圖（圓形 / 5吋 / 7吋），右側呈現 3 型號規格比較表（螢幕尺寸、UI 風格、投屏導航、IP67/藍牙、車況顯示）與選型要點 |
| **07** | `slide_07_dashcam_dvr.html` | 行車記錄器 DVR 與影像整合系列 | `/zh/products-zh/dashcam-zh/` 及 4 子頁 | `dvr-6318-zh_dvr-6318-hero-transparent-v2-1536x698.png`<br>`dvr-868n-zh_dvr-868n-hero-transparent.png`<br>`dvr-9902a-zh_dvr-9902a-hero-transparent.png`<br>`dvr-integration-zh_dvr-integration-hero-transparent-1536x739.png` | **【一圖多型號】** 左側切換展示 4 款 DVR 產品圖，右側規格表對照 **4 款方案**：`無屏 868N`、`無屏 6318`、`5-7吋屏 9902A`、`影像模組整合方案` |
| **08** | `slide_08_tbox_tracker.html` | 車載通訊盒 TBOX 與防盜定位追蹤器 | `/zh/products-zh/telematics-box-dtu-zh/` 及 6 子頁 | `tbox-t530-zh_t530-hero-transparent-v3-2.png`<br>`tbox-obd-zh_obd-hero-transparent.png`<br>`tbox-tm03-lte-zh_tm03-lte-hero-transparent-v2.png`<br>`us868-zh_us868-hero-transparent.png` | **【一圖多型號】** 左側切換檢視產品圖，右側規格表對照 **6 款車載終端**：`TBOX T530`、`TBOX OBD`、`TM03-LTE`、`T006`、`US868 防盜定位器`、`US8391 電動車智能中控` |
| **09** | `slide_09_dtu_industrial.html` | 工業數據傳輸單元 DTU 系列 | `/zh/products-pre-beta-zh/.../dtu-mk-i-zh/`<br>`dtu-mk-ii-zh` | `dtu-mk-i-zh_dtu_mk_i-1-opt-1-1536x772.png`<br>`dtu-mk-ii-zh_dtu_mk_ii-1-opt-1536x779.png`<br>`dtu-mk-i-zh_dtu-elevator-installation-chinese-20260629-1024x683.png` | **【一圖多型號】** 整合 `DTU MK-I` 與 `DTU MK-II` 雙型號規格表、介面腳位（2-Pin/4-Pin/8-Pin）與電梯/工業物聯網安裝接線示意圖 |
| **10** | `slide_10_solutions_overview.html` | 從場景出發：六大解決方案與客戶痛點 | `/zh/iot-solutions-zh/` | `iot-solutions-zh_usky-opt-v16-solutions-banner-image-1536x576.webp` | 深海軍藍專區風格：上方呈現「硬體終端 → 雲端伺服器 → 運算服務」端到雲架構，下方列出 B2B 六大痛點與六大方案入口 |
| **11** | `slide_11_solution_twowheel_fleet.html` | 核心方案（一）：電動二輪車 ＆ 車隊管理 | `/zh/electric-two-wheelers-solution-zh/`<br>`/zh/fleet-management-solution-zh/` | `electric-two-wheelers-solution-zh_solution-entry-two-wheel-768x432.png`<br>`fleet-management-solution-zh_fleet-admin-traditional-768x463.png` | 雙欄對比呈現「電動二輪車（儀表/DVR/TBOX/App/OTA）」與「車隊管理（即時監控/調度/駕駛行為分析）」一站式方案 |
| **12** | `slide_12_solution_battery_bms.html` | 核心方案（二）：共享換電 ＆ 電池 BMS 方案 | `/zh/battery-sharing-rental-solution-zh/`<br>`/zh/battery-bms-solution-zh/` | `battery-sharing-rental-solution-zh_solution-entry-battery-swap-768x432.png`<br>`battery-bms-solution-zh_bms-cloud-diagram-restored-20261102.jpg` | 呈現充換電站租賃營運閉環與多組電池 BMS 通訊保護、健康度監測與雲端架構圖 |
| **13** | `slide_13_solution_logistics_risk.html` | 核心方案（三）：三輪物流車 ＆ 車輛風控可視化 | `/zh/three-wheel-logistics-solution-zh/`<br>`/zh/vehicle-risk-data-visualization-solution-zh/` | `three-wheel-logistics-solution-zh_usky-opt-v16-tri-bike-white1.webp`<br>`vehicle-risk-data-visualization-solution-zh_solution-entry-risk-data-768x284.png` | 針對三輪車配送調度/載重監控與租賃風控告警、資料可視化決策支援做場景說明 |
| **14** | `slide_14_cooperation_odm_platform.html` | 合作模式（一）：OEM / ODM 製造與雲端平台 | `/zh/cooperation-models-zh/`<br>`/zh/oem-odm-development-zh/`<br>`/zh/service-platform-zh/` | `cooperation-models-zh_usky-opt-v16-cooperation-mode-odm-hd.webp`<br>`service-platform-zh_service-platform-hero-zh-20261102-768x379.png` | 雙欄卡片展現「OEM / ODM 開發到量產（9 大節點）」與「服務平台（Web 後台 / App / API / 數據管理）」 |
| **15** | `slide_15_cooperation_vehicle_integration.html` | 合作模式（二）：車廠前裝整合與專案導入流程 | `/zh/vehicle-system-integration-zh/`<br>`/zh/about-us-zh/` | `cooperation-models-zh_usky-opt-v16-cooperation-mode-vehicle-hd.webp`<br>`oem-odm-development-zh_usky-opt-v16-oem-quality-factory-ai-768x364.webp` | 呈現車廠前裝合作、整車 CAN/UART/BLE/4G/GNSS 系統整合架構，以及 5 階段專案導入里程碑 |
| **16** | `slide_16_contact_cta.html` | 合作洽詢流程與聯絡我們 | `/zh/contact-zh/`<br>`/zh/home-zh/` | `contact-zh_usky-opt-v16-contact-meeting-room-768x576.webp`<br>`logo_us-svg-opt1.png` | 青藍漸層收尾頁：4 步洽詢流程（提交需求 → 需求釐清 → 方案建議 → 專案啟動）、台北汐止地址、服務時間與跨國合作窗口 |

---

## 區塊 C — 官網 vs. 參考 PPTX 內容缺口與「能不能加」評估表

對照 `crawl_data/ref_pptx_outline.md`（97 頁）與天唯官網實測內容，完成以下商業加分維度評估：

| 參考檔來源章節 / 頁碼 | 天唯官網現況缺口 | 能不能加進天唯簡報 | 若能加，建議轉化寫法（僅基於天唯既有事實） |
| :--- | :--- | :---: | :--- |
| **Slide 04–05**：GNSS 技術分級總覽（標準定位 / 授時 / 慣導 DR / 高精 RTK 技術定位與名詞對照表） | 官網雖有 GPS/北斗定位模組與高精度授時模組頁面，但缺少「技術分類導覽矩陣」與縮寫說明（如 GNSS、SIP、LNA、1PPS、DTU、TBOX、BMS） | **✅ 可安全中性補充** | 在 Slide 04/05 角落或導言區加入簡潔的「技術與名詞速查標籤」（僅解釋天唯官網已出現的專有名詞：GNSS 多星系、SIP 封裝、LNA、1PPS 授時、CAN/BMS 介接），不引入天唯未載明的 DR/RTK 實測值。 |
| **Slide 06–09 & 11–38**：產品概覽矩陣表與單頁多型號技術參數對照表（封裝尺寸、支援星系、介面、功耗、典型特徵） | 天唯官網每個模組（如 `USB5027-SIP`、`UT727S`、`UO-365T` 等）各自獨立成頁，缺少「跨型號橫向選型比較表」 | **✅ 可安全中性補充** | **強烈建議採用**：將官網各產品子頁已公開的尺寸（如 `11×11 mm`、`7×7×1.1 mm`）、支援星系（GPS/BDS/GLONASS/QZSS）、介面（UART/I2C/SPI/CAN/BLE）整理為 Slide 04–09 的「一圖多型號規格對照表」，大幅提升 B2B 客戶選型效率。 |
| **Slide 12–16 & 39–51**：各型號研發量產進度表（ES / CS / MP 時程節點） | 官網未揭露各型號目前的 ES / CS / MP 具體月份與開發進度 | **⛔ 屬他牌專屬／禁止加入** | 嚴禁編造或借用參考檔的 ES/CS/MP 時程；天唯簡報改以官網已有的「可量產導入 / 專案客製 / 開發板驗證」狀態標註即可。 |
| **Slide 05 & 20–38**：車規級認證標章與極端數據（IATF 16949、AEC-Q100、ASIL-B、-40~85°C 耐溫、公分級 RTK 實測精度） | 官網僅載明「通過多項國際標準與認證」及部分型號的 IP67（如 5 吋儀表），未列出具體車規標準代號與未經實測的耐溫/精度數字 | **⚠️ 需補充天唯實據才能加** | 簡報內嚴禁擅自填入 IATF 16949、ASIL-B 或具體耐溫/公分級精度；目前按官網原文呈現「通過多項國際標準與認證」與已載明規格（如 `IP67`、`雙 1080P`），若後續您提供天唯實據清單，Phase 2 可隨時補入。 |
| **Slide 64–67**：ODM 專案成熟階段與研發測試能力（需求→架構→打樣→驗證→量產各階段產出物） | 天唯官網 `about-us-zh` 與 `cooperation-models-zh` 已具備「5 階段一條龍流程」與「9 大 ODM 服務節點」，但文字較分散 | **✅ 可安全中性補充** | 在 Slide 14–15 將天唯官網既有的「需求訪談 → 方案設計 → 樣品打樣 → 測試驗證 → 量產導入」重新結構化為視覺化里程碑圖表，強化 ODM 專業可信度。 |
| **Slide 68–76 & 86–95**：垂直應用場景切入點（車隊管理、二輪車、共享資產、T-Box、物流調度）與「客戶痛點 → 方案對應」 | 官網 `iot-solutions-zh` 已有六大痛點與六大方案，但分散於 7 個頁面 | **✅ 可安全中性補充** | 在 Slide 10–13 以「客戶痛點標籤 ➔ 天唯硬體組合（儀表/DVR/TBOX/BMS） ➔ 雲端平台價值」的三段式架構呈現，完全採用天唯官網真實案例（電動二輪車、車隊、換電站、BMS、三輪物流、風控可視化）。 |
| **Slide 66 & 77**：測試設備照片與特定研發團隊人數/算法宣稱 | 參考檔含有移遠內部測試儀器照片與專屬技術名（如 QuecRTK） | **⛔ 屬他牌專屬禁止加入** | 嚴禁帶入任何移遠品牌名、QuecRTK 名稱或測試設備照片；圖片 100% 使用本次爬取自天唯官網的 `src/assets/` 真實圖片。 |

---

## 🚦 Phase 1 審查閘門確認事項

請您審閱以上 **視覺基準（區塊 A）**、**16 頁簡報大綱（區塊 B）** 與 **內容缺口評估（區塊 C）**，並回覆確認：
1. **16 頁大綱與型號分組方式** 是否需要增刪或調整頁序？
2. **區塊 C 中標記「⚠️ 需補充天唯實據才能加」的項目**（如具體認證名稱、耐溫範圍、定位精度數值等），是否需要補充天唯真實規格，或維持目前僅依官網公開資訊呈現？

確認後我將立即啟動 **Phase 2**（建置 `src/theme.css`、`src/engine.js`、逐頁開發 `src/slides/slide_01..16.html`、執行 `build.py` 打包單檔與離線 ZIP，並完成 `qa_check.py` 1920x1080 與 `file://` 全自動驗收）。
