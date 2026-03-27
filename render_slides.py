#!/usr/bin/env python3
"""
Rednote Slide Renderer
Converts slides.json into PNG image cards using Playwright
Usage: py -3.11 render_slides.py <slides.json> <output_dir> [--size 3:4|4:5|9:16]
"""

import argparse
import base64
import html as _html
import json
import re
import sys
from pathlib import Path
from playwright.sync_api import sync_playwright

# ── Defaults ──────────────────────────────────────────────────────────
DEFAULT_W = 1080
DEFAULT_H = 1440

ASPECT_RATIOS = {
    "3:4":  (1080, 1440),
    "4:5":  (1080, 1350),
    "9:16": (1080, 1920),
}

# ── Palette — darkened greys for contrast ─────────────────────────────
RED       = "#FF2442"
YELLOW_BG = "#FFF3B0"
YELLOW_BD = "#FFD700"
WHITE     = "#FFFFFF"
DARK      = "#1A1A1A"
GREY      = "#444444"
LIGHT     = "#777777"
LINE      = "#D9D9D9"

FONTS = '"Microsoft YaHei", "PingFang SC", "Noto Sans SC", "Helvetica Neue", Arial, sans-serif'
MONO  = '"Consolas", "Fira Code", "Cascadia Code", "Courier New", monospace'

# ── Tip callout color variants ────────────────────────────────────────
TIP_VARIANTS = {
    "tip":     {"bg": "#EDF6FF", "border": "#3B82F6"},
    "warning": {"bg": "#FFF8E1", "border": "#F59E0B"},
    "note":    {"bg": "#ECFDF5", "border": "#10B981"},
}


# ── Helpers ───────────────────────────────────────────────────────────

def process_bold(text):
    """Convert **text** markdown bold to <strong> HTML tags."""
    return re.sub(r'\*\*([^*]+)\*\*', r'<strong>\1</strong>', text)


def make_base_css(W, H):
    return f"""
* {{ margin: 0; padding: 0; box-sizing: border-box; }}
body {{
  width: {W}px; height: {H}px;
  background: {WHITE};
  font-family: {FONTS};
  color: {DARK};
  overflow: hidden;
  position: relative;
}}
strong {{ font-weight: 700; }}
.top-bar {{ width: 100%; height: 12px; background: {RED}; }}
.wrap {{
  padding: 60px 80px 72px 80px;
  height: calc(100% - 12px);
  display: flex;
  flex-direction: column;
}}
.bot-anchor {{
  margin-top: auto;
  padding-top: 48px;
  display: flex;
  align-items: center;
  gap: 16px;
}}
.bot-anchor .bar {{
  height: 4px; border-radius: 2px;
  background: {RED};
  flex: 0 0 64px;
}}
.bot-anchor .line {{
  height: 1px;
  background: {LINE};
  flex: 1;
}}
.page-num {{
  position: absolute;
  bottom: 28px; right: 64px;
  font-size: 26px; color: {LIGHT}; font-weight: 300;
  letter-spacing: 2px;
}}
"""


def bot_anchor():
    return "<div class='bot-anchor'><div class='bar'></div><div class='line'></div></div>"


def page(inner_css, body, num, total, W, H):
    base = make_base_css(W, H)
    return f"""<!DOCTYPE html><html><head><meta charset="UTF-8"><style>
{base}
{inner_css}
</style></head><body>
<div class="top-bar"></div>
<div class="wrap">{body}</div>
<div class="page-num">{num} / {total}</div>
</body></html>"""


# ── Slide Renderers ───────────────────────────────────────────────────

def cover(s, n, t, W, H):
    meta = f"<div class='meta'>{s.get('reading_time','')}</div>" if s.get('reading_time') else ""
    src  = f"<div class='src'>{s.get('source','')}</div>" if s.get('source') else ""
    sub_raw = s.get('subtitle', '')
    sub  = f"<div class='sub'>{process_bold(sub_raw)}</div>" if sub_raw else ""
    css = f"""
    .wrap {{ align-items: center; justify-content: center; text-align: center; }}
    .meta {{ font-size: 28px; color:{LIGHT}; margin-bottom: 44px; }}
    .sep  {{ width: 80px; height: 6px; background:{RED}; border-radius: 3px;
             margin: 0 auto 56px auto; }}
    .ttl  {{ font-size: 80px; font-weight: 900; line-height: 1.25;
             color:{DARK}; margin-bottom: 40px; }}
    .sub  {{ font-size: 36px; color:{GREY}; line-height: 1.7; margin-bottom: 44px; }}
    .src  {{ font-size: 26px; color:{LIGHT}; }}
    """
    body = f"{meta}<div class='sep'></div><div class='ttl'>{s.get('title','')}</div>{sub}{src}"
    return page(css, body, n, t, W, H)


def content(s, n, t, W, H):
    h    = f"<div class='hd'>{s.get('heading','')}</div>" if s.get('heading') else ""
    raw  = s.get('body', '')
    paras = [process_bold(p.strip().replace('\n', '<br>')) for p in raw.split('\n\n') if p.strip()]
    paras_html = "".join(f"<p>{p}</p>" for p in paras)
    css = f"""
    .hd {{
      font-size: 56px; font-weight: 800; line-height: 1.3;
      color: {DARK}; margin-bottom: 48px;
      padding-bottom: 24px; border-bottom: 4px solid {LINE};
    }}
    .body-wrap {{
      display: flex;
      flex-direction: column;
      gap: 36px;
    }}
    p {{
      font-size: 42px; font-weight: 500; color: {DARK}; line-height: 1.85;
      margin: 0;
    }}
    """
    body = f"{h}<div class='body-wrap'>{paras_html}</div>{bot_anchor()}"
    return page(css, body, n, t, W, H)


def bullets(s, n, t, W, H):
    h     = f"<div class='hd'>{s.get('heading','')}</div>" if s.get('heading') else ""
    items = [process_bold(item) for item in s.get('items', [])]
    css   = f"""
    .hd  {{
      font-size: 56px; font-weight: 800; line-height: 1.3;
      color: {DARK}; margin-bottom: 48px;
      padding-bottom: 24px; border-bottom: 4px solid {LINE};
    }}
    .grid {{
      display: flex;
      gap: 56px;
    }}
    .col {{
      flex: 1;
      display: flex;
      flex-direction: column;
      border-right: 1px solid {LINE};
      padding-right: 28px;
    }}
    .col:last-child {{ border-right: none; padding-right: 0; }}
    ul   {{ list-style: none; padding: 0; margin: 0;
            display: flex; flex-direction: column;
            gap: 8px; }}
    li   {{
      font-size: 36px; font-weight: 500; color: {DARK}; line-height: 1.65;
      padding: 16px 0 16px 36px;
      border-bottom: 1px solid {LINE};
      position: relative;
    }}
    li:last-child {{ border-bottom: none; }}
    li::before {{
      content: "·";
      position: absolute; left: 8px;
      color: {RED}; font-weight: 900; font-size: 40px; line-height: 1.3;
    }}
    """
    mid   = (len(items) + 1) // 2
    col1  = "".join(f"<li>{item}</li>" for item in items[:mid])
    col2  = "".join(f"<li>{item}</li>" for item in items[mid:])
    body  = f"{h}<div class='grid'><div class='col'><ul>{col1}</ul></div><div class='col'><ul>{col2}</ul></div></div>{bot_anchor()}"
    return page(css, body, n, t, W, H)


def quote(s, n, t, W, H):
    ctx = f"<div class='ctx'>{s.get('context','')}</div>" if s.get('context') else ""
    aut = f"<div class='aut'>—— {s['author']}</div>" if s.get('author') else ""
    css = f"""
    .ctx {{ font-size: 34px; font-weight: 500; color:{GREY}; line-height:1.7; margin-bottom: 52px; }}
    .box {{
      background:{YELLOW_BG}; border-left: 12px solid {YELLOW_BD};
      padding: 64px 56px; border-radius: 0 24px 24px 0;
      display: flex; align-items: center;
    }}
    .qt  {{ font-size: 44px; font-weight: 700; color:{DARK}; line-height: 1.75; }}
    .aut {{ font-size: 30px; color:{GREY}; margin-top: 40px; }}
    """
    body = f"{ctx}<div class='box'><div><div class='qt'>{s.get('text','')}</div>{aut}</div></div>{bot_anchor()}"
    return page(css, body, n, t, W, H)


def section(s, n, t, W, H):
    num  = str(s.get('number', '')).zfill(2)
    desc = f"<div class='desc'>{s['description']}</div>" if s.get('description') else ""
    css  = f"""
    .ctr  {{ flex:1; display:flex; flex-direction:column; justify-content:center; }}
    .bg-n {{ font-size:160px; font-weight:900; color:#F2F2F2; line-height:1;
             margin-bottom:-16px; letter-spacing:-4px; }}
    .ttl  {{ font-size: 60px; font-weight:900; color:{DARK}; line-height:1.2;
             margin-bottom: 36px; }}
    .bar  {{ width:80px; height:8px; background:{RED}; border-radius:4px;
             margin-bottom: 36px; }}
    .desc {{ font-size: 34px; font-weight: 500; color:{GREY}; line-height:1.7; }}
    """
    body = f"""<div class='ctr'>
      {"<div class='bg-n'>" + num + "</div>" if num.strip('0') else ""}
      <div class='ttl'>{s.get('title','')}</div>
      <div class='bar'></div>{desc}
    </div>"""
    return page(css, body, n, t, W, H)


def code_slide(s, n, t, W, H):
    h       = f"<div class='hd'>{s.get('heading','')}</div>" if s.get('heading') else ""
    cap     = f"<div class='cap'>{process_bold(s.get('caption',''))}</div>" if s.get('caption') else ""
    lang    = s.get('language', '')
    badge   = f"<div class='lang-badge'>{lang}</div>" if lang else ""
    code_raw = _html.escape(s.get('code', ''))
    css = f"""
    .hd {{
      font-size: 56px; font-weight: 800; line-height: 1.3;
      color: {DARK}; margin-bottom: 40px;
      padding-bottom: 24px; border-bottom: 4px solid {LINE};
    }}
    .code-wrap {{
      display: flex; flex-direction: column;
    }}
    .lang-badge {{
      background: {RED}; color: #fff;
      font-size: 24px; font-weight: 700; letter-spacing: 1px;
      padding: 10px 24px; border-radius: 10px 10px 0 0;
      align-self: flex-start;
      font-family: {MONO};
    }}
    .code-box {{
      background: #1E1E2E; border-radius: 0 16px 16px 16px;
      padding: 44px 48px;
    }}
    pre {{
      margin: 0;
      font-family: {MONO};
      font-size: 34px; color: #CDD6F4; line-height: 1.8;
      white-space: pre-wrap; word-break: break-all;
    }}
    .cap {{
      font-size: 34px; font-weight: 500; color: {GREY}; line-height: 1.7; margin-top: 36px;
    }}
    """
    body = f"{h}<div class='code-wrap'>{badge}<div class='code-box'><pre>{code_raw}</pre></div></div>{cap}{bot_anchor()}"
    return page(css, body, n, t, W, H)


def image_slide(s, n, t, W, H):
    h   = f"<div class='hd'>{s.get('heading','')}</div>" if s.get('heading') else ""
    cap = f"<div class='cap'>{process_bold(s.get('caption',''))}</div>" if s.get('caption') else ""
    img_path = s.get('image_path', '')
    if img_path:
        try:
            raw  = Path(img_path).read_bytes()
            b64  = base64.b64encode(raw).decode()
            ext  = Path(img_path).suffix.lower().lstrip('.')
            mime = {'jpg': 'jpeg', 'jpeg': 'jpeg', 'png': 'png',
                    'gif': 'gif', 'webp': 'webp', 'svg': 'svg+xml'}.get(ext, 'png')
            img_tag = f"<img src='data:image/{mime};base64,{b64}' />"
        except Exception as e:
            img_tag = f"<div class='img-err'>图片加载失败: {_html.escape(str(e))}</div>"
    else:
        img_tag = "<div class='img-err'>未指定 image_path</div>"
    css = f"""
    .hd {{
      font-size: 56px; font-weight: 800; line-height: 1.3;
      color: {DARK}; margin-bottom: 40px;
      padding-bottom: 24px; border-bottom: 4px solid {LINE};
    }}
    .img-wrap {{
      display: flex; align-items: center; justify-content: center;
      overflow: hidden;
    }}
    img {{
      max-width: 100%; max-height: 100%;
      object-fit: contain; border-radius: 16px;
    }}
    .cap {{
      font-size: 34px; font-weight: 500; color: {GREY}; line-height: 1.7;
      margin-top: 36px; text-align: center;
    }}
    .img-err {{ font-size: 34px; color: {RED}; }}
    """
    body = f"{h}<div class='img-wrap'>{img_tag}</div>{cap}{bot_anchor()}"
    return page(css, body, n, t, W, H)


def steps_slide(s, n, t, W, H):
    h = f"<div class='hd'>{s.get('heading','')}</div>" if s.get('heading') else ""
    steps = s.get('steps', [])
    steps_html = ""
    for idx, step in enumerate(steps, 1):
        title = process_bold(step.get('title', ''))
        body_text = process_bold(step.get('body', '')) if step.get('body') else ""
        body_div = f"<div class='step-body'>{body_text}</div>" if body_text else ""
        steps_html += f"""<div class='step'>
          <div class='step-head'>
            <div class='step-num'>{idx}</div>
            <div class='step-title'>{title}</div>
          </div>
          {body_div}
        </div>"""
    css = f"""
    .hd {{
      font-size: 56px; font-weight: 800; line-height: 1.3;
      color: {DARK}; margin-bottom: 48px;
      padding-bottom: 24px; border-bottom: 4px solid {LINE};
    }}
    .steps-wrap {{
      display: flex;
      flex-direction: column;
      gap: 28px;
    }}
    .step {{
      padding-bottom: 28px;
      border-bottom: 1px solid {LINE};
    }}
    .step:last-child {{
      border-bottom: none;
      padding-bottom: 0;
    }}
    .step-head {{
      display: flex;
      align-items: center;
      gap: 20px;
    }}
    .step-num {{
      width: 44px; height: 44px;
      background: {RED}; color: {WHITE};
      border-radius: 50%;
      font-size: 24px; font-weight: 700;
      display: flex; align-items: center; justify-content: center;
      flex-shrink: 0;
    }}
    .step-title {{
      font-size: 40px; font-weight: 700; color: {DARK}; line-height: 1.4;
    }}
    .step-body {{
      font-size: 34px; font-weight: 500; color: {GREY}; line-height: 1.7;
      margin-top: 12px; padding-left: 64px;
    }}
    """
    body = f"{h}<div class='steps-wrap'>{steps_html}</div>{bot_anchor()}"
    return page(css, body, n, t, W, H)


def tip_slide(s, n, t, W, H):
    h = f"<div class='hd'>{s.get('heading','')}</div>" if s.get('heading') else ""
    variant = s.get('variant', 'tip')
    colors = TIP_VARIANTS.get(variant, TIP_VARIANTS['tip'])
    icon = s.get('icon', '💡')
    body_text = process_bold(s.get('body', ''))
    css = f"""
    .hd {{
      font-size: 56px; font-weight: 800; line-height: 1.3;
      color: {DARK}; margin-bottom: 48px;
      padding-bottom: 24px; border-bottom: 4px solid {LINE};
    }}
    .tip-box {{
      background: {colors['bg']};
      border-left: 10px solid {colors['border']};
      border-radius: 0 20px 20px 0;
      padding: 44px;
      display: flex;
      gap: 24px;
      align-items: flex-start;
    }}
    .tip-icon {{
      font-size: 48px; line-height: 1; flex-shrink: 0;
    }}
    .tip-body {{
      font-size: 40px; font-weight: 500; color: {DARK}; line-height: 1.75;
    }}
    """
    body = f"{h}<div class='tip-box'><div class='tip-icon'>{icon}</div><div class='tip-body'>{body_text}</div></div>{bot_anchor()}"
    return page(css, body, n, t, W, H)


def ending(s, n, t, W, H):
    cta  = s.get('cta', '关注我，持续更新 ✨')
    raw  = s.get('summary', '')
    paras = [process_bold(p.strip().replace('\n', '<br>')) for p in raw.split('\n\n') if p.strip()]
    paras_html = "".join(f"<p>{p}</p>" for p in paras)
    css  = f"""
    .summ {{
      display: flex;
      flex-direction: column;
      gap: 28px;
    }}
    .summ p {{
      font-size: 40px; font-weight: 500; color: {DARK}; line-height: 1.82;
      margin: 0;
    }}
    .sep  {{ width: 100%; height: 2px; background: {LINE}; margin: 44px 0 36px; }}
    .cta  {{
      font-size: 36px; font-weight: 700; color: {RED};
      border: 3px solid {RED}; border-radius: 60px;
      padding: 28px 52px; text-align: center;
    }}
    """
    body = f"<div class='summ'>{paras_html}</div><div class='sep'></div><div class='cta'>{cta}</div>{bot_anchor()}"
    return page(css, body, n, t, W, H)


# ── Dispatcher ────────────────────────────────────────────────────────

RENDERERS = {
    "cover":   cover,
    "content": content,
    "bullets": bullets,
    "quote":   quote,
    "section": section,
    "code":    code_slide,
    "image":   image_slide,
    "steps":   steps_slide,
    "tip":     tip_slide,
    "ending":  ending,
}


# ── Main ──────────────────────────────────────────────────────────────

def render(json_path: str, output_dir: str, size: str = "3:4"):
    W, H = ASPECT_RATIOS.get(size, (DEFAULT_W, DEFAULT_H))

    data   = json.loads(Path(json_path).read_text(encoding="utf-8"))
    slides = data["slides"]
    total  = len(slides)
    out    = Path(output_dir)
    out.mkdir(parents=True, exist_ok=True)

    with sync_playwright() as p:
        browser = p.chromium.launch()
        pg = browser.new_page(viewport={"width": W, "height": H})

        for i, slide in enumerate(slides, 1):
            stype  = slide.get("type", "content")
            fn     = RENDERERS.get(stype, content)
            html   = fn(slide, i, total, W, H)
            pg.set_content(html, wait_until="networkidle")
            path = out / f"slide_{i:02d}.png"
            pg.screenshot(path=str(path), full_page=False)
            print(f"  [ok] slide {i:02d}/{total}  [{stype}]  -> {path.name}")

        browser.close()

    print(f"\n[done] {total} slides -> {output_dir}")

    if "caption" in data:
        cap = out / "caption.txt"
        cap.write_text(data["caption"], encoding="utf-8")
        print(f"[caption] -> {cap}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Render Rednote slides")
    parser.add_argument("json_path", help="Path to slides.json")
    parser.add_argument("output_dir", help="Output directory for PNGs")
    parser.add_argument("--size", default="3:4", choices=["3:4", "4:5", "9:16"],
                        help="Aspect ratio (default: 3:4)")
    args = parser.parse_args()
    render(args.json_path, args.output_dir, args.size)
