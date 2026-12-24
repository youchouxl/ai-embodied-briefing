#!/usr/bin/env python3
"""Portable automated media & anti-Error-153 validator for AI & Embodied AI Briefing Site."""

import json
import pathlib
import re
import subprocess
import sys

BASE = pathlib.Path(__file__).resolve().parent
ARCHIVE_PATH = BASE / "briefing_archive.json"
HTML_PATH = BASE / "index.html"
UA = "Mozilla/5.0 (compatible; Google-Agent; +https://developers.google.com/crawling/docs/crawlers-fetchers/google-agent)"


def curl_check(url: str, max_time: int = 20):
    try:
        out = subprocess.check_output(
            [
                "curl", "-sS", "-L", "--retry", "2", "--retry-delay", "1",
                "--max-time", str(max_time), "-A", UA,
                "-o", "/dev/null" if sys.platform != "win32" else "NUL",
                "-w", "%{http_code}|||%{content_type}|||%{size_download}",
                url,
            ],
            text=True,
            stderr=subprocess.DEVNULL,
        )
        parts = out.strip().split("|||")
        code = int(parts[0]) if parts[0].isdigit() else -1
        ctype = parts[1].lower() if len(parts) > 1 else ""
        size = int(float(parts[2])) if len(parts) > 2 else 0
        return code, ctype, size
    except Exception:
        return -1, "error", 0


def curl_json(url: str, max_time: int = 15):
    try:
        out = subprocess.check_output(
            [
                "curl", "-sS", "-L", "--retry", "2", "--max-time", str(max_time),
                "-A", UA, "-w", "\n%{http_code}", url,
            ],
            text=True,
            stderr=subprocess.DEVNULL,
        )
        body, code_str = out.rsplit("\n", 1)
        code = int(code_str.strip()) if code_str.strip().isdigit() else -1
        return code, json.loads(body) if code == 200 else None
    except Exception:
        return -1, None


def main():
    errors = []
    if not HTML_PATH.exists():
        print(f"[FAIL] Missing HTML: {HTML_PATH}")
        sys.exit(1)

    html = HTML_PATH.read_text(encoding="utf-8")
    if re.search(r"<iframe[^>]*youtube", html, re.IGNORECASE) or "youtube.com/embed/" in html.lower():
        errors.append("Found forbidden YouTube <iframe> / embed URL in HTML (causes Error 153).")
    else:
        print("[PASS] Zero YouTube <iframe> / embed URLs found in HTML.")

    data = json.loads(ARCHIVE_PATH.read_text(encoding="utf-8"))
    all_items = []
    for section in ("daily", "weekly"):
        for issue in data.get(section, []):
            for it in issue.get("items", []):
                all_items.append((section, issue.get("date", ""), it))

    yt_total = yt_ok = img_items = img_total = img_ok = 0
    for section, date, it in all_items:
        m = it.get("media") or {}
        yt = m.get("youtube")
        if yt and yt.get("id"):
            yt_total += 1
            vid = yt["id"]
            oembed_url = f"https://www.youtube.com/oembed?url=https://www.youtube.com/watch?v={vid}&format=json"
            code, oj = curl_json(oembed_url)
            if code != 200 or not oj:
                errors.append(f"YouTube oEmbed failed ({code}) for {it['id']} ({vid})")
                continue
            thumb = yt.get("thumbnail") or f"https://i.ytimg.com/vi/{vid}/hqdefault.jpg"
            tcode, tct, tsize = curl_check(thumb)
            if tcode != 200 or "image" not in tct or tsize < 3000:
                errors.append(f"YouTube thumb failed ({tcode}, {tct}, {tsize}B) for {it['id']}: {thumb}")
                continue
            yt_ok += 1
        imgs = m.get("images") or []
        if imgs:
            img_items += 1
            for idx, im in enumerate(imgs):
                img_total += 1
                icode, ict, isize = curl_check(im.get("url", ""))
                if icode != 200 or "image" not in ict or isize < 500:
                    errors.append(f"Image failed ({icode}, {ict}, {isize}B) for {it['id']}[{idx}]")
                else:
                    img_ok += 1

    print(f"Total items: {len(all_items)} | YouTube: {yt_ok}/{yt_total} | Images: {img_ok}/{img_total} ({img_items} items)")
    if errors:
        for e in errors:
            print("  -", e)
        sys.exit(1)
    print("[PASS] All media checks succeeded with zero errors.")


if __name__ == "__main__":
    main()
