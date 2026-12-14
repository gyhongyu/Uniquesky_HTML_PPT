/* ==========================================================================
   Uniquesky HTML Presentation Engine
   - 1920x1080 proportional viewport scaling
   - Fullscreen API + Keyboard / Presenter Clicker + Touch Swipe
   - Chapter Drawer + Offline ZIP detection + Interactive Tabs
   ========================================================================== */
(function () {
  "use strict";

  const BASE_W = 1920;
  const BASE_H = 1080;

  const stage = document.getElementById("deck-stage");
  const slides = Array.from(document.querySelectorAll(".slide"));
  const counterEl = document.getElementById("ctrl-counter");
  const drawer = document.getElementById("chapter-drawer");
  const drawerGrid = document.getElementById("drawer-grid");
  const btnPrev = document.getElementById("btn-prev");
  const btnNext = document.getElementById("btn-next");
  const btnChapters = document.getElementById("btn-chapters");
  const btnFullscreen = document.getElementById("btn-fullscreen");
  const btnPrint = document.getElementById("btn-print");

  let currentIndex = 0;

  // 1. Scale 1920x1080 canvas to fit any viewport cleanly
  function rescale() {
    if (!stage) return;
    const vw = window.innerWidth;
    const vh = window.innerHeight;
    const scale = Math.min(vw / BASE_W, vh / BASE_H);
    stage.style.transform = `translate(-50%, -50%) scale(${scale})`;
  }

  // 2. Navigate to slide index
  function goToSlide(idx) {
    if (!slides.length) return;
    const target = Math.max(0, Math.min(idx, slides.length - 1));
    slides.forEach((s, i) => {
      s.classList.toggle("active", i === target);
    });
    currentIndex = target;

    if (counterEl) {
      const cur = String(currentIndex + 1).padStart(2, "0");
      const tot = String(slides.length).padStart(2, "0");
      counterEl.textContent = `${cur} / ${tot}`;
    }

    // Update drawer active state
    if (drawerGrid) {
      Array.from(drawerGrid.querySelectorAll(".drawer-item")).forEach((btn, i) => {
        btn.classList.toggle("active", i === currentIndex);
      });
    }

    // Sync URL hash without scrolling
    if (history.replaceState) {
      history.replaceState(null, "", `#slide-${currentIndex + 1}`);
    }
  }

  function nextSlide() {
    if (currentIndex < slides.length - 1) goToSlide(currentIndex + 1);
  }

  function prevSlide() {
    if (currentIndex > 0) goToSlide(currentIndex - 1);
  }

  // 3. Build Chapter Drawer
  function buildDrawer() {
    if (!drawerGrid) return;
    drawerGrid.innerHTML = "";
    slides.forEach((slide, i) => {
      const title = slide.getAttribute("data-title") || `Slide ${i + 1}`;
      const btn = document.createElement("button");
      btn.type = "button";
      btn.className = "drawer-item";
      btn.innerHTML = `<span class="drawer-item__num">${String(i + 1).padStart(2, "0")}</span><span>${title}</span>`;
      btn.addEventListener("click", () => {
        goToSlide(i);
        toggleDrawer(false);
      });
      drawerGrid.appendChild(btn);
    });
  }

  function toggleDrawer(force) {
    if (!drawer) return;
    const open = typeof force === "boolean" ? force : !drawer.classList.contains("open");
    drawer.classList.toggle("open", open);
    document.body.classList.toggle("controls-pinned", open);
  }

  // 4. Fullscreen toggle
  function toggleFullscreen() {
    if (!document.fullscreenElement) {
      document.documentElement.requestFullscreen().catch(() => {});
    } else {
      document.exitFullscreen().catch(() => {});
    }
  }

  // 5. Interactive Tabs & Model Switchers inside slides
  function initInteractiveTabs() {
    // Generic tab groups: [data-tab-group] with .tab-btn[data-tab] and [data-tab-panel]
    document.querySelectorAll("[data-tab-group]").forEach((group) => {
      const buttons = group.querySelectorAll(".tab-btn[data-tab]");
      const panels = group.querySelectorAll("[data-tab-panel]");
      buttons.forEach((btn) => {
        btn.addEventListener("click", (e) => {
          e.stopPropagation();
          const target = btn.getAttribute("data-tab");
          buttons.forEach((b) => b.classList.toggle("active", b === btn));
          panels.forEach((p) => {
            p.style.display = p.getAttribute("data-tab-panel") === target ? "" : "none";
          });
        });
      });
    });

    // Product showcase switcher: [data-showcase] with buttons/rows [data-switch-target]
    document.querySelectorAll("[data-showcase]").forEach((container) => {
      const imgEl = container.querySelector("[data-showcase-img]");
      const modelEl = container.querySelector("[data-showcase-model]");
      const descEl = container.querySelector("[data-showcase-desc]");
      const triggers = container.querySelectorAll("[data-switch-target]");

      triggers.forEach((tr) => {
        tr.addEventListener("click", (e) => {
          e.stopPropagation();
          const imgSrc = tr.getAttribute("data-img");
          const modelName = tr.getAttribute("data-model");
          const descText = tr.getAttribute("data-desc");
          const key = tr.getAttribute("data-switch-target");

          if (imgEl && imgSrc) imgEl.src = imgSrc;
          if (modelEl && modelName) modelEl.textContent = modelName;
          if (descEl && descText) descEl.textContent = descText;

          triggers.forEach((item) => {
            const match = item.getAttribute("data-switch-target") === key;
            if (item.classList.contains("tab-btn")) {
              item.classList.toggle("active", match);
            } else if (item.tagName === "TR") {
              item.classList.toggle("row-highlight", match);
            }
          });
        });
      });
    });
  }

  // 6. Keyboard & Presenter Clicker Controls
  document.addEventListener("keydown", (e) => {
    if (e.target && ["INPUT", "TEXTAREA", "SELECT"].includes(e.target.tagName)) return;

    const videoModal = document.getElementById("video-modal");
    if (videoModal && videoModal.classList.contains("open")) {
      const vp = document.getElementById("video-player");
      if (e.key === "Escape") {
        e.preventDefault();
        closeVideo();
      } else if (e.key === " ") {
        e.preventDefault();
        if (vp) {
          if (vp.paused) vp.play().catch(() => {});
          else vp.pause();
        }
      } else if (e.key === "ArrowRight" || e.key === "PageDown") {
        e.preventDefault();
        closeVideo();
        nextSlide();
      }
      return;
    }

    switch (e.key) {
      case "ArrowRight":
      case "ArrowDown":
      case "PageDown":
      case " ":
        e.preventDefault();
        nextSlide();
        break;
      case "ArrowLeft":
      case "ArrowUp":
      case "PageUp":
        e.preventDefault();
        prevSlide();
        break;
      case "Home":
        e.preventDefault();
        goToSlide(0);
        break;
      case "End":
        e.preventDefault();
        goToSlide(slides.length - 1);
        break;
      case "f":
      case "F":
        e.preventDefault();
        toggleFullscreen();
        break;
      case "Escape":
        toggleDrawer(false);
        break;
    }
  });

  // 7. Touch Swipe Support
  let touchStartX = 0;
  let touchStartY = 0;
  document.addEventListener("touchstart", (e) => {
    touchStartX = e.changedTouches[0].clientX;
    touchStartY = e.changedTouches[0].clientY;
  }, { passive: true });

  document.addEventListener("touchend", (e) => {
    const dx = e.changedTouches[0].clientX - touchStartX;
    const dy = e.changedTouches[0].clientY - touchStartY;
    if (Math.abs(dx) > 50 && Math.abs(dx) > Math.abs(dy)) {
      if (dx < 0) nextSlide();
      else prevSlide();
    }
  }, { passive: true });

  // 8. Wire Control Buttons
  if (btnPrev) btnPrev.addEventListener("click", prevSlide);
  if (btnNext) btnNext.addEventListener("click", nextSlide);
  if (btnChapters) btnChapters.addEventListener("click", () => toggleDrawer());
  if (btnFullscreen) btnFullscreen.addEventListener("click", toggleFullscreen);
  if (btnPrint) btnPrint.addEventListener("click", () => window.print());

  document.addEventListener("click", (e) => {
    if (drawer && drawer.classList.contains("open")) {
      if (!drawer.contains(e.target) && e.target !== btnChapters) {
        toggleDrawer(false);
      }
    }
  });

  // 8.5 Language Switcher (繁體中文 / English)
  let currentLang = "zh";
  const textNodeOriginals = new WeakMap();

  function injectNavbarLangToggles() {
    document.querySelectorAll(".usky-navbar__right").forEach((rightBox) => {
      if (rightBox.querySelector("[data-lang-btn]")) return;
      const toggle = document.createElement("div");
      toggle.className = "lang-toggle";
      toggle.setAttribute("role", "group");
      toggle.setAttribute("aria-label", "Language Switcher");
      toggle.innerHTML =
        '<button type="button" class="lang-toggle__btn active" data-lang-btn="zh">繁體中文</button>' +
        '<button type="button" class="lang-toggle__btn" data-lang-btn="en">English</button>';
      rightBox.insertBefore(toggle, rightBox.firstChild);
    });
  }

  function translateTextNodes(root, lang, dict) {
    const walker = document.createTreeWalker(root, NodeFilter.SHOW_TEXT, null);
    let node;
    while ((node = walker.nextNode())) {
      const parent = node.parentElement;
      if (!parent || ["SCRIPT", "STYLE"].includes(parent.tagName)) continue;
      if (parent.closest("[data-lang-btn]")) continue;

      if (!textNodeOriginals.has(node)) {
        textNodeOriginals.set(node, node.nodeValue);
      }
      const orig = textNodeOriginals.get(node);
      if (lang === "zh") {
        node.nodeValue = orig;
        continue;
      }
      const trimmed = orig.replace(/\s+/g, " ").trim();
      if (trimmed && dict[trimmed]) {
        const leading = orig.match(/^\s*/)[0];
        const trailing = orig.match(/\s*$/)[0];
        node.nodeValue = leading + dict[trimmed] + trailing;
      }
    }
  }

  function setLang(lang) {
    const dict = window.__ZH_TO_EN__ || {};
    currentLang = lang === "en" ? "en" : "zh";

    // Translate attributes on slides & switchers
    document.querySelectorAll("[data-title], [data-model], [data-desc]").forEach((el) => {
      ["data-title", "data-model", "data-desc"].forEach((attr) => {
        const val = el.getAttribute(attr);
        if (!val) return;
        const zhAttr = attr + "-zh";
        if (!el.hasAttribute(zhAttr)) el.setAttribute(zhAttr, val);
        const orig = el.getAttribute(zhAttr);
        el.setAttribute(attr, currentLang === "en" && dict[orig] ? dict[orig] : orig);
      });
    });

    translateTextNodes(document.body, currentLang, dict);
    buildDrawer();
    goToSlide(currentIndex);

    document.querySelectorAll("[data-lang-btn]").forEach((btn) => {
      btn.classList.toggle("active", btn.getAttribute("data-lang-btn") === currentLang);
    });
    document.documentElement.lang = currentLang === "en" ? "en" : "zh-Hant";
  }

  function initLangSwitcher() {
    injectNavbarLangToggles();
    document.querySelectorAll("[data-lang-btn]").forEach((btn) => {
      btn.addEventListener("click", (e) => {
        e.stopPropagation();
        setLang(btn.getAttribute("data-lang-btn"));
      });
    });
  }

  // 8.6 Fullscreen Video Modal (Hidden Logo Trigger on Slide 01)
  const videoModalEl = document.getElementById("video-modal");
  const videoPlayerEl = document.getElementById("video-player");
  const videoCloseBtn = document.getElementById("video-modal-close");
  const heroLogoTrigger = document.getElementById("hero-video-trigger");

  function openVideo() {
    if (!videoModalEl || !videoPlayerEl) return;
    videoModalEl.classList.add("open");
    videoModalEl.setAttribute("aria-hidden", "false");
    videoPlayerEl.currentTime = 0;
    videoPlayerEl.play().catch(() => {});
  }

  function closeVideo() {
    if (!videoModalEl || !videoPlayerEl) return;
    videoPlayerEl.pause();
    videoModalEl.classList.remove("open");
    videoModalEl.setAttribute("aria-hidden", "true");
  }

  if (heroLogoTrigger) {
    heroLogoTrigger.addEventListener("click", (e) => {
      e.stopPropagation();
      openVideo();
    });
  }
  if (videoCloseBtn) {
    videoCloseBtn.addEventListener("click", (e) => {
      e.stopPropagation();
      closeVideo();
    });
  }
  if (videoPlayerEl) {
    videoPlayerEl.addEventListener("ended", closeVideo);
  }

  // 9. Init on load
  window.addEventListener("resize", rescale);
  rescale();
  buildDrawer();
  initInteractiveTabs();
  initLangSwitcher();

  // Read initial slide from hash
  const m = window.location.hash.match(/^#slide-(\d+)$/);
  const initIdx = m ? parseInt(m[1], 10) - 1 : 0;
  goToSlide(initIdx);

  // Expose API for QA / automation
  window.__DECK__ = {
    goToSlide,
    nextSlide,
    prevSlide,
    setLang,
    openVideo,
    closeVideo,
    getCount: () => slides.length,
    getCurrent: () => currentIndex,
  };
})();
