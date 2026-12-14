import hashlib
import io
import json
import os
import re
import urllib.parse
import urllib.request
from collections import deque

from PIL import Image
from playwright.sync_api import sync_playwright

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
CRAWL_DIR = os.path.join(BASE_DIR, "crawl_data")
REF_SHOTS_DIR = os.path.join(CRAWL_DIR, "ref_screenshots")
ASSETS_DIR = os.path.join(BASE_DIR, "src", "assets")

os.makedirs(CRAWL_DIR, exist_ok=True)
os.makedirs(REF_SHOTS_DIR, exist_ok=True)
os.makedirs(ASSETS_DIR, exist_ok=True)

SEED_URLS = [
    "https://unique-sky.com.tw/zh/home-zh/",
    "https://unique-sky.com.tw/zh/products-zh/",
    "https://unique-sky.com.tw/zh/products-zh/smart-modules-zh/",
    "https://unique-sky.com.tw/zh/products-zh/instrument-cluster-zh/",
    "https://unique-sky.com.tw/zh/products-zh/dashcam-zh/",
    "https://unique-sky.com.tw/zh/products-zh/telematics-box-dtu-zh/",
    "https://unique-sky.com.tw/zh/iot-solutions-zh/",
    "https://unique-sky.com.tw/zh/cooperation-models-zh/",
    "https://unique-sky.com.tw/zh/about-us-zh/",
    "https://unique-sky.com.tw/zh/contact-zh/",
]

SCREENSHOT_SLUGS = {
    "home-zh",
    "products-zh",
    "smart-modules-zh",
    "instrument-cluster-zh",
    "dashcam-zh",
    "telematics-box-dtu-zh",
    "iot-solutions-zh",
    "cooperation-models-zh",
    "about-us-zh",
}


def normalize_url(url: str) -> str:
    parsed = urllib.parse.urlparse(url)
    path = parsed.path
    if not path.endswith("/"):
        path += "/"
    return urllib.parse.urlunparse((parsed.scheme, parsed.netloc, path, "", "", ""))


def is_valid_zh_url(url: str) -> bool:
    parsed = urllib.parse.urlparse(url)
    if parsed.netloc != "unique-sky.com.tw":
        return False
    if not parsed.path.startswith("/zh/"):
        return False
    lower = parsed.path.lower()
    if any(ext in lower for ext in [".jpg", ".jpeg", ".png", ".webp", ".gif", ".svg", ".pdf", ".zip"]):
        return False
    return True


def url_to_slug(url: str) -> str:
    path = urllib.parse.urlparse(url).path.strip("/")
    parts = [p for p in path.split("/") if p and p != "zh"]
    return parts[-1] if parts else "home-zh"


def sanitize_filename(name: str) -> str:
    name = re.sub(r"[^a-zA-Z0-9_\-]+", "_", name).strip("_")
    return name[:60] or "image"


def download_and_optimize_image(url: str, semantic_prefix: str, seen_hashes: dict) -> dict | None:
    try:
        req = urllib.request.Request(
            url,
            headers={"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/125.0.0.0"},
        )
        with urllib.request.urlopen(req, timeout=20) as resp:
            data = resp.read()
    except Exception as e:
        print(f"  [WARN] Failed to download {url}: {e}")
        return None

    content_hash = hashlib.md5(data).hexdigest()
    if content_hash in seen_hashes:
        return {"filename": seen_hashes[content_hash], "url": url, "dedup": True}

    try:
        img = Image.open(io.BytesIO(data))
        img.verify()
        img = Image.open(io.BytesIO(data))
    except Exception as e:
        print(f"  [WARN] Invalid image {url}: {e}")
        return None

    orig_w, orig_h = img.size
    fmt = (img.format or "PNG").upper()

    # Skip tiny tracking pixels or 1x1 spacers
    if orig_w < 16 or orig_h < 16:
        return None

    # Resize if wider than 1600px
    resized = False
    if orig_w > 1600:
        new_h = int(orig_h * (1600 / orig_w))
        img = img.resize((1600, new_h), Image.Resampling.LANCZOS)
        resized = True

    parsed_path = urllib.parse.urlparse(url).path
    orig_base = os.path.splitext(os.path.basename(parsed_path))[0]
    ext = os.path.splitext(parsed_path)[1].lower()
    if ext not in [".png", ".jpg", ".jpeg", ".webp", ".gif"]:
        ext = ".png" if img.mode in ("RGBA", "LA", "P") else ".jpg"

    clean_name = f"{sanitize_filename(semantic_prefix)}_{sanitize_filename(orig_base)}"
    filename = f"{clean_name}{ext}"
    out_path = os.path.join(ASSETS_DIR, filename)

    # Avoid collision with different hash
    counter = 1
    while os.path.exists(out_path):
        filename = f"{clean_name}_{counter}{ext}"
        out_path = os.path.join(ASSETS_DIR, filename)
        counter += 1

    save_kwargs = {}
    if ext in [".jpg", ".jpeg"]:
        if img.mode in ("RGBA", "LA", "P"):
            img = img.convert("RGB")
        save_kwargs = {"quality": 88, "optimize": True}
    elif ext == ".png":
        save_kwargs = {"optimize": True}
    elif ext == ".webp":
        save_kwargs = {"quality": 88}

    img.save(out_path, **save_kwargs)
    seen_hashes[content_hash] = filename
    return {
        "filename": filename,
        "url": url,
        "width": img.size[0],
        "height": img.size[1],
        "orig_width": orig_w,
        "orig_height": orig_h,
        "resized": resized,
        "format": fmt,
        "size_bytes": os.path.getsize(out_path),
    }


EXTRACT_PAGE_JS = """() => {
    const cleanText = (el) => (el ? el.innerText.replace(/\\s+/g, ' ').trim() : '');

    // 1. Discover internal /zh/ links
    const links = [];
    document.querySelectorAll('a[href]').forEach(a => {
        const href = a.href;
        const text = cleanText(a);
        if (href && href.includes('unique-sky.com.tw/zh/')) {
            links.push({ text, href });
        }
    });

    // 2. Main content extraction (exclude header/footer noise where possible, keep structured blocks)
    const mainEl = document.querySelector('main') || document.body;
    const headings = [];
    mainEl.querySelectorAll('h1, h2, h3, h4').forEach(h => {
        const t = cleanText(h);
        if (t) headings.push({ tag: h.tagName.toLowerCase(), text: t });
    });

    const paragraphs = [];
    mainEl.querySelectorAll('p, li').forEach(p => {
        const t = cleanText(p);
        if (t && t.length > 1) paragraphs.push({ tag: p.tagName.toLowerCase(), text: t });
    });

    const tables = [];
    mainEl.querySelectorAll('table').forEach(tbl => {
        const rows = [];
        tbl.querySelectorAll('tr').forEach(tr => {
            const cells = [];
            tr.querySelectorAll('th, td').forEach(td => cells.push(cleanText(td)));
            if (cells.some(c => c)) rows.push(cells);
        });
        if (rows.length) tables.push(rows);
    });

    // 3. Images (including header logo and main images)
    const images = [];
    document.querySelectorAll('img').forEach(img => {
        const src = img.currentSrc || img.src || img.getAttribute('data-src') || '';
        if (!src || src.startsWith('data:')) return;
        const inHeader = !!img.closest('header');
        const inFooter = !!img.closest('footer');
        images.push({
            src,
            alt: (img.alt || '').trim(),
            width: img.naturalWidth || img.width || 0,
            height: img.naturalHeight || img.height || 0,
            role: inHeader ? 'logo_or_header' : (inFooter ? 'footer' : 'content')
        });
    });

    // 4. Design Tokens via getComputedStyle
    const pickStyle = (selector) => {
        const el = document.querySelector(selector);
        if (!el) return null;
        const cs = window.getComputedStyle(el);
        return {
            selector,
            color: cs.color,
            backgroundColor: cs.backgroundColor,
            fontFamily: cs.fontFamily,
            fontSize: cs.fontSize,
            fontWeight: cs.fontWeight,
            lineHeight: cs.lineHeight,
            borderRadius: cs.borderRadius,
            boxShadow: cs.boxShadow,
            border: cs.border,
            padding: cs.padding
        };
    };

    const rootCs = window.getComputedStyle(document.documentElement);
    const cssVars = {};
    for (let i = 0; i < rootCs.length; i++) {
        const prop = rootCs[i];
        if (prop.startsWith('--wp--preset--color--') || prop.startsWith('--wp--preset--font') || prop.startsWith('--ast-') || prop.startsWith('--global-')) {
            cssVars[prop] = rootCs.getPropertyValue(prop).trim();
        }
    }

    const tokens = {
        body: pickStyle('body'),
        header: pickStyle('header, .site-header, .wp-block-template-part'),
        nav_link: pickStyle('header nav a, .wp-block-navigation-item__content'),
        h1: pickStyle('main h1, h1'),
        h2: pickStyle('main h2, h2'),
        h3: pickStyle('main h3, h3'),
        primary_button: pickStyle('.wp-block-button__link, a.button, button.button, .ast-button, a[class*="btn"]'),
        card: pickStyle('.wp-block-group.has-background, .wp-block-column.has-background, .uagb-ifb-content, article, .card'),
        table: pickStyle('main table'),
        table_th: pickStyle('main table th'),
        footer: pickStyle('footer, .site-footer'),
        css_vars: cssVars
    };

    return {
        title: document.title,
        url: window.location.href,
        links,
        headings,
        paragraphs,
        tables,
        images,
        tokens
    };
}"""


def main():
    visited = set()
    queue = deque([normalize_url(u) for u in SEED_URLS])
    pages_data = []
    all_tokens = {}
    image_candidates = []

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        context = browser.new_context(viewport={"width": 1440, "height": 900}, locale="zh-TW")
        page = context.new_page()

        while queue:
            url = queue.popleft()
            if url in visited:
                continue
            visited.add(url)
            slug = url_to_slug(url)
            print(f"[CRAWL] {slug} -> {url}")

            try:
                page.goto(url, wait_until="load", timeout=45000)
                page.wait_for_timeout(1500)
            except Exception as e:
                print(f"  [ERR] Failed loading {url}: {e}")
                continue

            data = page.evaluate(EXTRACT_PAGE_JS)
            pages_data.append({
                "slug": slug,
                "url": url,
                "title": data["title"],
                "headings": data["headings"],
                "paragraphs": data["paragraphs"],
                "tables": data["tables"],
                "images": data["images"],
            })

            all_tokens[slug] = data["tokens"]

            # Screenshot representative pages
            if slug in SCREENSHOT_SLUGS:
                shot_path = os.path.join(REF_SHOTS_DIR, f"{slug}.png")
                try:
                    page.screenshot(path=shot_path, full_page=True)
                    print(f"  [SHOT] Saved {shot_path}")
                except Exception as e:
                    print(f"  [WARN] Screenshot failed for {slug}: {e}")

            # Queue newly discovered /zh/ links
            for lk in data["links"]:
                norm = normalize_url(lk["href"])
                if is_valid_zh_url(norm) and norm not in visited:
                    queue.append(norm)

            # Collect image candidates
            for img in data["images"]:
                image_candidates.append((slug, img))

        browser.close()

    # Download and optimize images
    print(f"\n[IMAGES] Processing {len(image_candidates)} image references...")
    seen_url_map = {}
    seen_hashes = {}
    downloaded_assets = []

    for slug, img in image_candidates:
        src = img["src"]
        if src in seen_url_map:
            continue
        prefix = "logo" if img["role"] == "logo_or_header" else slug
        res = download_and_optimize_image(src, prefix, seen_hashes)
        if res:
            seen_url_map[src] = res["filename"]
            res["source_slug"] = slug
            res["alt"] = img["alt"]
            res["role"] = img["role"]
            if not res.get("dedup"):
                downloaded_assets.append(res)

    # Save site_content.json
    site_content_path = os.path.join(CRAWL_DIR, "site_content.json")
    with open(site_content_path, "w", encoding="utf-8") as f:
        json.dump(
            {
                "total_pages": len(pages_data),
                "pages": pages_data,
                "assets": downloaded_assets,
                "url_to_asset": seen_url_map,
            },
            f,
            ensure_ascii=False,
            indent=2,
        )

    # Save design_tokens.json
    tokens_path = os.path.join(CRAWL_DIR, "design_tokens.json")
    with open(tokens_path, "w", encoding="utf-8") as f:
        json.dump(all_tokens, f, ensure_ascii=False, indent=2)

    print(f"\n[DONE] Crawled {len(pages_data)} pages, downloaded {len(downloaded_assets)} unique images.")
    print(f"  - {site_content_path}")
    print(f"  - {tokens_path}")


if __name__ == "__main__":
    main()
