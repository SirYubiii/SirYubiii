from pathlib import Path
import base64
from playwright.sync_api import sync_playwright
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
CARDS_DIR = ROOT / "assets" / "cards"
ULAR_TANGGA_SRC = Path(
    r"C:\Users\Ayubi\.gemini\antigravity\brain\fbeebaf0-ca9f-4917-bbf9-7aa8bb4898f9\scratch\work-sources\ular-tangga-ipb.png"
)
BRAIN_DIR = Path(
    r"C:\Users\Ayubi\.gemini\antigravity\brain\190787dc-e44f-499f-8d5c-b1cc274dc808"
)
SCRATCH_DIR = BRAIN_DIR / "scratch"
PREVIEW_PNG = BRAIN_DIR / "repo-cards-preview.png"

CARD_W = 540
CARD_H = 324
WEBP_QUALITY = 86


def image_to_data_uri(path: Path) -> str:
    raw = path.read_bytes()
    b64 = base64.b64encode(raw).decode("ascii")
    return f"data:image/png;base64,{b64}"


def shared_styles() -> str:
    return """
    * {
      box-sizing: border-box;
      margin: 0;
      padding: 0;
    }

    :root {
      --outer-border: #D4B898;
      --footer-bg: #FAE2C6;
      --footer-border: #D4B898;
      --badge-bg: #44578C;
      --badge-text: #FAE2C6;
      --title-color: #44578C;
      --label-color: #4A5B82;

      --canvas-top: #FDF4E7;
      --canvas-bottom: #FAE2C6;
      --canvas-dot: rgba(68, 87, 140, 0.11);
      --win-bg: #FFFBF4;
      --win-surface: #FDF4E7;
      --win-header: #F6DFC2;
      --win-border: rgba(101, 124, 175, 0.28);
      --win-hairline: rgba(101, 124, 175, 0.18);
      --ink-strong: #44578C;
      --ink-mid: #4A5B82;
      --ink-soft: #657CAF;
      --ink-faint: rgba(68, 87, 140, 0.58);
      --code-bg: #FBF0DF;
      --code-kw: #44578C;
      --code-fn: #657CAF;
      --code-str: #8A5A32;
      --code-txt: #36456E;
      --accent-fill: #44578C;
      --accent-on: #FAE2C6;
      --accent-soft: rgba(101, 124, 175, 0.15);
      --accent-mid: rgba(68, 87, 140, 0.28);
      --bar-primary: #44578C;
      --bar-secondary: #657CAF;
      --bar-muted: #B6C3DE;
      --curve-stroke: #44578C;
      --curve-secondary: #8A5A32;
      --ribbon-fill: rgba(101, 124, 175, 0.18);
      --skel-strong: rgba(68, 87, 140, 0.26);
      --skel-soft: rgba(101, 124, 175, 0.18);
      --pill-bg: rgba(101, 124, 175, 0.14);
      --pill-border: rgba(101, 124, 175, 0.30);
      --pill-warm-bg: rgba(180, 122, 66, 0.14);
      --pill-warm-border: rgba(180, 122, 66, 0.30);
      --win-shadow: 0 10px 26px rgba(68, 87, 140, 0.10);
    }

    body[data-theme="dark"] {
      --outer-border: #2F3C59;
      --footer-bg: #1D2538;
      --footer-border: #2F3C59;
      --badge-bg: #FAE2C6;
      --badge-text: #161C2B;
      --title-color: #FAE2C6;
      --label-color: #9BB3E8;

      --canvas-top: #161C2B;
      --canvas-bottom: #25304A;
      --canvas-dot: rgba(155, 179, 232, 0.11);
      --win-bg: #1A2234;
      --win-surface: #161C2B;
      --win-header: #212B42;
      --win-border: rgba(155, 179, 232, 0.22);
      --win-hairline: rgba(155, 179, 232, 0.14);
      --ink-strong: #FAE2C6;
      --ink-mid: #C8D3EC;
      --ink-soft: #9BB3E8;
      --ink-faint: rgba(155, 179, 232, 0.60);
      --code-bg: #131926;
      --code-kw: #FAE2C6;
      --code-fn: #9BB3E8;
      --code-str: #E5BC8C;
      --code-txt: #D3DDF2;
      --accent-fill: #FAE2C6;
      --accent-on: #161C2B;
      --accent-soft: rgba(155, 179, 232, 0.14);
      --accent-mid: rgba(250, 226, 198, 0.26);
      --bar-primary: #FAE2C6;
      --bar-secondary: #9BB3E8;
      --bar-muted: #4A5F8F;
      --curve-stroke: #FAE2C6;
      --curve-secondary: #9BB3E8;
      --ribbon-fill: rgba(155, 179, 232, 0.16);
      --skel-strong: rgba(250, 226, 198, 0.24);
      --skel-soft: rgba(155, 179, 232, 0.18);
      --pill-bg: rgba(155, 179, 232, 0.15);
      --pill-border: rgba(155, 179, 232, 0.30);
      --pill-warm-bg: rgba(250, 226, 198, 0.14);
      --pill-warm-border: rgba(250, 226, 198, 0.30);
      --win-shadow: 0 12px 28px rgba(7, 10, 18, 0.42);
    }

    html, body {
      width: 540px;
      height: 324px;
      overflow: hidden;
      background: transparent;
      font-family: 'Outfit', 'Segoe UI', -apple-system, BlinkMacSystemFont, sans-serif;
      -webkit-font-smoothing: antialiased;
      text-rendering: geometricPrecision;
    }

    .card {
      position: relative;
      width: 540px;
      height: 324px;
      border-radius: 14px;
      overflow: hidden;
      display: flex;
      flex-direction: column;
      background: var(--footer-bg);
    }

    .card::after {
      content: "";
      position: absolute;
      inset: 0;
      border-radius: 14px;
      border: 1.2px solid var(--outer-border);
      pointer-events: none;
      z-index: 20;
    }

    .preview {
      position: relative;
      width: 100%;
      height: 248px;
      flex: 0 0 248px;
      overflow: hidden;
      background: linear-gradient(155deg, var(--canvas-top) 0%, var(--canvas-bottom) 100%);
    }

    .preview-grid-bg::before {
      content: "";
      position: absolute;
      inset: 0;
      background-image: radial-gradient(var(--canvas-dot) 1px, transparent 1px);
      background-size: 16px 16px;
      pointer-events: none;
    }

    .footer {
      width: 100%;
      height: 76px;
      flex: 0 0 76px;
      background: var(--footer-bg);
      border-top: 1px solid var(--footer-border);
      padding: 0 20px;
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 12px;
      position: relative;
      z-index: 10;
    }

    .footer-left {
      display: flex;
      align-items: center;
      gap: 12px;
      min-width: 0;
    }

    .badge {
      width: 28px;
      height: 28px;
      flex: 0 0 28px;
      border-radius: 6px;
      background: var(--badge-bg);
      color: var(--badge-text);
      display: flex;
      align-items: center;
      justify-content: center;
      font-family: 'Outfit', sans-serif;
      font-weight: 700;
      line-height: 1;
    }

    .badge-1 { font-size: 13px; letter-spacing: 0.02em; }
    .badge-2 { font-size: 11px; letter-spacing: 0.02em; }
    .badge-3 { font-size: 9.5px; letter-spacing: -0.02em; }

    .card-title {
      font-family: 'Outfit', sans-serif;
      font-size: 16px;
      font-weight: 500;
      color: var(--title-color);
      line-height: 1.2;
      white-space: nowrap;
      overflow: hidden;
      text-overflow: ellipsis;
    }

    .card-label {
      font-family: 'Outfit', sans-serif;
      font-size: 13px;
      font-weight: 400;
      color: var(--label-color);
      line-height: 1.2;
      white-space: nowrap;
      flex-shrink: 0;
    }

    /* Shared docked studio/app frame */
    .docked-window {
      position: absolute;
      left: 18px;
      right: 18px;
      top: 14px;
      bottom: 0;
      border-radius: 10px 10px 0 0;
      background: var(--win-bg);
      border: 1px solid var(--win-border);
      border-bottom: none;
      box-shadow: var(--win-shadow);
      display: flex;
      flex-direction: column;
      overflow: hidden;
    }

    .win-topbar {
      height: 29px;
      flex-shrink: 0;
      background: var(--win-header);
      border-bottom: 1px solid var(--win-hairline);
      padding: 0 12px;
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 8px;
    }

    .win-topbar-left {
      display: flex;
      align-items: center;
      gap: 8px;
      min-width: 0;
    }

    .win-dots {
      display: flex;
      align-items: center;
      gap: 4.5px;
      flex-shrink: 0;
    }

    .win-dot {
      width: 5.5px;
      height: 5.5px;
      border-radius: 999px;
      background: var(--ink-faint);
    }

    .win-title {
      font-size: 10.5px;
      font-weight: 500;
      color: var(--ink-strong);
      white-space: nowrap;
      overflow: hidden;
      text-overflow: ellipsis;
    }

    .win-pill {
      font-size: 9px;
      font-weight: 500;
      color: var(--ink-mid);
      background: var(--accent-soft);
      border: 1px solid var(--win-hairline);
      padding: 2px 7px;
      border-radius: 999px;
      white-space: nowrap;
      flex-shrink: 0;
    }

    .mono {
      font-family: 'JetBrains Mono', 'Cascadia Code', Consolas, monospace;
    }

    /* Card 1: Ular Tangga screenshot */
    .game-shot {
      width: 100%;
      height: 100%;
      object-fit: cover;
      object-position: center 12%;
      display: block;
    }

    /* Card 2: Jupyter Notebook */
    .nb-body {
      flex: 1;
      padding: 11px 12px 10px 12px;
      display: flex;
      flex-direction: column;
      justify-content: space-between;
      gap: 8px;
    }

    .nb-cell {
      display: grid;
      grid-template-columns: 38px 1fr;
      gap: 7px;
      align-items: start;
    }

    .nb-prompt {
      font-size: 8.5px;
      color: var(--ink-faint);
      padding-top: 6px;
      text-align: right;
      white-space: nowrap;
    }

    .nb-code {
      background: var(--code-bg);
      border: 1px solid var(--win-hairline);
      border-left: 2.5px solid var(--bar-primary);
      border-radius: 6px;
      padding: 6px 10px;
      font-size: 9.2px;
      line-height: 1.48;
      color: var(--code-txt);
      white-space: pre;
    }

    .kw { color: var(--code-kw); font-weight: 500; }
    .fn { color: var(--code-fn); }
    .st { color: var(--code-str); }

    .nb-output {
      background: var(--win-surface);
      border: 1px solid var(--win-hairline);
      border-radius: 6px;
      padding: 7px 10px 5px 10px;
      display: flex;
      flex-direction: column;
      gap: 3px;
    }

    .nb-output-head {
      display: flex;
      align-items: center;
      justify-content: space-between;
      font-size: 8.5px;
      font-weight: 500;
      color: var(--ink-mid);
    }

    .nb-output-tag {
      font-size: 8px;
      color: var(--ink-soft);
      letter-spacing: 0.2px;
    }

    /* Card 3: R Studio / Quantitative Methods */
    .r-split {
      flex: 1;
      display: grid;
      grid-template-columns: 1.02fr 1.12fr;
      min-height: 0;
    }

    .r-code-pane {
      border-right: 1px solid var(--win-hairline);
      display: flex;
      flex-direction: column;
      justify-content: space-between;
      background: var(--code-bg);
    }

    .r-lines {
      padding: 10px 10px 6px 8px;
      display: flex;
      flex-direction: column;
      gap: 3.5px;
      font-size: 8.8px;
      line-height: 1.42;
      color: var(--code-txt);
    }

    .r-line {
      display: flex;
      gap: 7px;
      white-space: pre;
    }

    .r-ln {
      width: 12px;
      text-align: right;
      color: var(--ink-faint);
      flex-shrink: 0;
      user-select: none;
    }

    .r-console {
      border-top: 1px solid var(--win-hairline);
      background: var(--win-header);
      padding: 6px 10px;
      font-size: 8.5px;
      color: var(--ink-mid);
      display: flex;
      align-items: center;
      justify-content: space-between;
    }

    .r-plot-pane {
      padding: 8px 11px 6px 11px;
      display: flex;
      flex-direction: column;
      justify-content: space-between;
      background: var(--win-bg);
    }

    .r-plot-head {
      display: flex;
      align-items: center;
      justify-content: space-between;
      margin-bottom: 2px;
    }

    .r-plot-title {
      font-size: 9.5px;
      font-weight: 500;
      color: var(--ink-strong);
    }

    .r-legend {
      display: flex;
      align-items: center;
      gap: 8px;
      font-size: 8px;
      color: var(--ink-soft);
    }

    .r-leg-item {
      display: inline-flex;
      align-items: center;
      gap: 3.5px;
    }

    .r-leg-dot {
      width: 5px;
      height: 5px;
      border-radius: 999px;
      background: var(--bar-secondary);
    }

    .r-leg-line {
      width: 10px;
      height: 1.8px;
      border-radius: 2px;
      background: var(--curve-stroke);
    }

    /* Card 4: Hospital CRUD Web App */
    .app-nav {
      height: 34px;
      flex-shrink: 0;
      background: var(--win-header);
      border-bottom: 1px solid var(--win-hairline);
      padding: 0 14px;
      display: flex;
      align-items: center;
      justify-content: space-between;
    }

    .app-brand {
      display: flex;
      align-items: center;
      gap: 7px;
    }

    .app-mark {
      width: 18px;
      height: 18px;
      border-radius: 5px;
      background: var(--accent-fill);
      display: flex;
      align-items: center;
      justify-content: center;
      flex-shrink: 0;
    }

    .app-brand-name {
      font-size: 11.5px;
      font-weight: 600;
      color: var(--ink-strong);
      letter-spacing: -0.1px;
    }

    .app-nav-links {
      display: flex;
      align-items: center;
      gap: 10px;
      font-size: 9.5px;
      color: var(--ink-soft);
    }

    .app-nav-active {
      color: var(--ink-strong);
      font-weight: 500;
      background: var(--accent-soft);
      padding: 2px 7px;
      border-radius: 999px;
    }

    .crud-bar {
      height: 35px;
      flex-shrink: 0;
      padding: 0 14px;
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 10px;
    }

    .crud-search {
      width: 164px;
      height: 22px;
      border-radius: 5px;
      border: 1px solid var(--win-border);
      background: var(--win-surface);
      padding: 0 8px;
      display: flex;
      align-items: center;
      gap: 6px;
    }

    .crud-actions {
      display: flex;
      align-items: center;
      gap: 7px;
    }

    .btn-outline {
      height: 22px;
      padding: 0 9px;
      border-radius: 5px;
      border: 1px solid var(--win-border);
      background: var(--win-surface);
      color: var(--ink-mid);
      font-size: 9.5px;
      font-weight: 500;
      display: inline-flex;
      align-items: center;
      gap: 4px;
    }

    .btn-primary {
      height: 22px;
      padding: 0 10px;
      border-radius: 5px;
      background: var(--accent-fill);
      color: var(--accent-on);
      font-size: 9.5px;
      font-weight: 500;
      display: inline-flex;
      align-items: center;
      gap: 4px;
    }

    .crud-table-wrap {
      flex: 1;
      margin: 0 14px;
      border: 1px solid var(--win-border);
      border-bottom: none;
      border-radius: 7px 7px 0 0;
      overflow: hidden;
      display: flex;
      flex-direction: column;
      background: var(--win-surface);
    }

    .crud-thead {
      height: 24px;
      background: var(--win-header);
      border-bottom: 1px solid var(--win-hairline);
      padding: 0 11px;
      display: grid;
      grid-template-columns: 0.92fr 1.32fr 0.92fr 1.15fr;
      align-items: center;
      font-size: 9px;
      font-weight: 500;
      color: var(--ink-strong);
      letter-spacing: 0.1px;
    }

    .crud-row {
      flex: 1;
      min-height: 28px;
      padding: 0 11px;
      display: grid;
      grid-template-columns: 0.92fr 1.32fr 0.92fr 1.15fr;
      align-items: center;
      border-bottom: 1px solid var(--win-hairline);
    }

    .crud-row:last-child {
      border-bottom: none;
    }

    .skel-bar {
      height: 6.5px;
      border-radius: 999px;
      background: var(--skel-soft);
    }

    .skel-bar.strong {
      background: var(--skel-strong);
    }

    .status-chip {
      width: 50px;
      height: 14px;
      border-radius: 999px;
      background: var(--pill-bg);
      border: 1px solid var(--pill-border);
      padding: 0 5px;
      display: inline-flex;
      align-items: center;
      gap: 4px;
    }

    .status-chip.warm {
      background: var(--pill-warm-bg);
      border-color: var(--pill-warm-border);
    }

    .status-dot {
      width: 4.5px;
      height: 4.5px;
      border-radius: 999px;
      background: var(--bar-primary);
      flex-shrink: 0;
    }

    .status-chip.warm .status-dot {
      background: var(--curve-secondary);
    }

    .status-line {
      height: 4.5px;
      flex: 1;
      border-radius: 999px;
      background: var(--skel-strong);
    }

    .sched-cell {
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 8px;
    }

    .row-ops {
      display: flex;
      align-items: center;
      gap: 4px;
    }

    .op-box {
      width: 11px;
      height: 11px;
      border-radius: 3px;
      border: 1px solid var(--win-border);
      background: var(--win-bg);
    }
    """


def render_card_html(
    theme: str,
    preview_html: str,
    badge_text: str,
    title: str,
    right_label: str,
    preview_extra_class: str = "preview-grid-bg",
) -> str:
    badge_len = len(badge_text)
    badge_cls = "badge-1" if badge_len == 1 else ("badge-2" if badge_len == 2 else "badge-3")
    return f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=Instrument+Serif&family=JetBrains+Mono:wght@400;500&family=Outfit:wght@400;500;600;700&display=swap" rel="stylesheet">
  <style>{shared_styles()}</style>
</head>
<body data-theme="{theme}">
  <div class="card">
    <div class="preview {preview_extra_class}">
      {preview_html}
    </div>
    <div class="footer">
      <div class="footer-left">
        <div class="badge {badge_cls}">{badge_text}</div>
        <div class="card-title">{title}</div>
      </div>
      <div class="card-label">{right_label}</div>
    </div>
  </div>
</body>
</html>"""


def preview_ular_tangga(img_data_uri: str) -> str:
    return f'<img class="game-shot" src="{img_data_uri}" alt="Ular Tangga Tata Tertib IPB">'


def preview_asah_data() -> str:
    return """
    <div class="docked-window">
      <div class="win-topbar">
        <div class="win-topbar-left">
          <div class="win-dots">
            <span class="win-dot"></span>
            <span class="win-dot"></span>
            <span class="win-dot"></span>
          </div>
          <span class="win-title">Exploratory Data Analysis &middot; Asah by Dicoding</span>
        </div>
        <span class="win-pill">Python 3</span>
      </div>
      <div class="nb-body">
        <div class="nb-cell">
          <div class="nb-prompt mono">In [1]:</div>
          <div class="nb-code mono"><span class="kw">import</span> pandas <span class="kw">as</span> pd
df = pd.<span class="fn">read_csv</span>(<span class="st">"dataset.csv"</span>)
dist = df.<span class="fn">groupby</span>(<span class="st">"category"</span>).<span class="fn">size</span>()</div>
        </div>
        <div class="nb-cell">
          <div class="nb-prompt mono">Out[1]:</div>
          <div class="nb-output">
            <div class="nb-output-head">
              <span>Distribution Overview</span>
              <span class="nb-output-tag">Grouped Frequency</span>
            </div>
            <svg viewBox="0 0 416 84" width="100%" height="84" fill="none" xmlns="http://www.w3.org/2000/svg" aria-hidden="true">
              <line x1="8" y1="14" x2="408" y2="14" stroke="var(--win-hairline)" stroke-width="1" stroke-dasharray="3 3"/>
              <line x1="8" y1="40" x2="408" y2="40" stroke="var(--win-hairline)" stroke-width="1" stroke-dasharray="3 3"/>
              <line x1="8" y1="65" x2="408" y2="65" stroke="var(--win-hairline)" stroke-width="1" stroke-dasharray="3 3"/>

              <rect x="20"  y="52" width="26" height="24" rx="3" fill="var(--bar-muted)"/>
              <rect x="64"  y="40" width="26" height="36" rx="3" fill="var(--bar-muted)"/>
              <rect x="108" y="28" width="26" height="48" rx="3" fill="var(--bar-secondary)"/>
              <rect x="152" y="19" width="26" height="57" rx="3" fill="var(--bar-secondary)"/>
              <rect x="196" y="10" width="26" height="66" rx="3" fill="var(--bar-primary)"/>
              <rect x="240" y="17" width="26" height="59" rx="3" fill="var(--bar-primary)"/>
              <rect x="284" y="27" width="26" height="49" rx="3" fill="var(--bar-secondary)"/>
              <rect x="328" y="38" width="26" height="38" rx="3" fill="var(--bar-muted)"/>
              <rect x="372" y="49" width="26" height="27" rx="3" fill="var(--bar-muted)"/>

              <path d="M 33 48 C 74 39, 118 24, 165 16 C 206 9, 240 13, 297 26 C 336 36, 364 44, 385 48"
                    stroke="var(--curve-secondary)" stroke-width="2" stroke-linecap="round" fill="none"/>

              <circle cx="33"  cy="48" r="2.7" fill="var(--win-surface)" stroke="var(--curve-secondary)" stroke-width="1.6"/>
              <circle cx="121" cy="26" r="2.7" fill="var(--win-surface)" stroke="var(--curve-secondary)" stroke-width="1.6"/>
              <circle cx="209" cy="11" r="3.1" fill="var(--curve-secondary)"/>
              <circle cx="297" cy="26" r="2.7" fill="var(--win-surface)" stroke="var(--curve-secondary)" stroke-width="1.6"/>
              <circle cx="385" cy="48" r="2.7" fill="var(--win-surface)" stroke="var(--curve-secondary)" stroke-width="1.6"/>

              <line x1="8" y1="77" x2="408" y2="77" stroke="var(--win-border)" stroke-width="1.1"/>
            </svg>
          </div>
        </div>
      </div>
    </div>
    """


def preview_metkuan() -> str:
    return """
    <div class="docked-window">
      <div class="win-topbar">
        <div class="win-topbar-left">
          <div class="win-dots">
            <span class="win-dot"></span>
            <span class="win-dot"></span>
            <span class="win-dot"></span>
          </div>
          <span class="win-title">Quantitative Methods &middot; model.R</span>
        </div>
        <span class="win-pill">R Script</span>
      </div>
      <div class="r-split">
        <div class="r-code-pane">
          <div class="r-lines mono">
            <div class="r-line"><span class="r-ln">1</span><span><span class="fn">library</span>(ggplot2)</span></div>
            <div class="r-line"><span class="r-ln">2</span><span>fit <span class="kw">&lt;-</span> <span class="fn">lm</span>(y ~ x, data = df)</span></div>
            <div class="r-line"><span class="r-ln">3</span><span>dens <span class="kw">&lt;-</span> <span class="fn">density</span>(df$x)</span></div>
            <div class="r-line"><span class="r-ln">4</span><span><span class="fn">ggplot</span>(df, <span class="fn">aes</span>(x, y)) +</span></div>
            <div class="r-line"><span class="r-ln">5</span><span>  <span class="fn">geom_point</span>() +</span></div>
            <div class="r-line"><span class="r-ln">6</span><span>  <span class="fn">geom_smooth</span>(method = <span class="st">"lm"</span>)</span></div>
            <div class="r-line"><span class="r-ln">7</span><span><span class="fn">summary</span>(fit)</span></div>
          </div>
          <div class="r-console mono">
            <span>&gt; source("model.R")</span>
            <span>Plots</span>
          </div>
        </div>
        <div class="r-plot-pane">
          <div class="r-plot-head">
            <span class="r-plot-title">Regression &amp; Density</span>
            <div class="r-legend">
              <span class="r-leg-item"><span class="r-leg-dot"></span>Observed</span>
              <span class="r-leg-item"><span class="r-leg-line"></span>Fitted</span>
            </div>
          </div>
          <svg viewBox="0 0 244 156" width="100%" height="156" fill="none" xmlns="http://www.w3.org/2000/svg" aria-hidden="true">
            <!-- Coordinate frame -->
            <rect x="34" y="8" width="198" height="120" rx="4" fill="var(--win-surface)" stroke="var(--win-hairline)" stroke-width="1"/>

            <!-- Subtle gridlines -->
            <line x1="34" y1="38" x2="232" y2="38" stroke="var(--win-hairline)" stroke-width="0.9" stroke-dasharray="3 3"/>
            <line x1="34" y1="68" x2="232" y2="68" stroke="var(--win-hairline)" stroke-width="0.9" stroke-dasharray="3 3"/>
            <line x1="34" y1="98" x2="232" y2="98" stroke="var(--win-hairline)" stroke-width="0.9" stroke-dasharray="3 3"/>
            <line x1="84" y1="8"  x2="84"  y2="128" stroke="var(--win-hairline)" stroke-width="0.9" stroke-dasharray="3 3"/>
            <line x1="134" y1="8" x2="134" y2="128" stroke="var(--win-hairline)" stroke-width="0.9" stroke-dasharray="3 3"/>
            <line x1="184" y1="8" x2="184" y2="128" stroke="var(--win-hairline)" stroke-width="0.9" stroke-dasharray="3 3"/>

            <!-- Soft density curve along lower margin -->
            <path d="M 46 127 C 72 126, 94 114, 118 96 C 134 84, 148 84, 164 96 C 186 113, 204 125, 224 127 Z"
                  fill="var(--accent-soft)"/>
            <path d="M 46 127 C 72 126, 94 114, 118 96 C 134 84, 148 84, 164 96 C 186 113, 204 125, 224 127"
                  stroke="var(--bar-secondary)" stroke-width="1.3" stroke-dasharray="3.5 3" fill="none"/>

            <!-- Confidence band -->
            <polygon points="48,100 220,17 220,39 48,118" fill="var(--ribbon-fill)"/>

            <!-- Regression line -->
            <line x1="48" y1="109" x2="220" y2="28" stroke="var(--curve-stroke)" stroke-width="2" stroke-linecap="round"/>

            <!-- Observed scatter points -->
            <circle cx="54"  cy="110" r="3" fill="var(--bar-secondary)"/>
            <circle cx="70"  cy="95"  r="3" fill="var(--bar-secondary)"/>
            <circle cx="84"  cy="98"  r="3" fill="var(--bar-secondary)"/>
            <circle cx="100" cy="81"  r="3" fill="var(--bar-secondary)"/>
            <circle cx="114" cy="83"  r="3" fill="var(--bar-secondary)"/>
            <circle cx="132" cy="66"  r="3" fill="var(--bar-secondary)"/>
            <circle cx="148" cy="64"  r="3" fill="var(--bar-secondary)"/>
            <circle cx="164" cy="51"  r="3" fill="var(--bar-secondary)"/>
            <circle cx="182" cy="49"  r="3" fill="var(--bar-secondary)"/>
            <circle cx="198" cy="34"  r="3" fill="var(--bar-secondary)"/>
            <circle cx="214" cy="32"  r="3" fill="var(--bar-secondary)"/>

            <!-- Axes lines -->
            <line x1="34" y1="8"   x2="34"  y2="128" stroke="var(--win-border)" stroke-width="1.2"/>
            <line x1="34" y1="128" x2="232" y2="128" stroke="var(--win-border)" stroke-width="1.2"/>

            <!-- Axis labels (structural only) -->
            <text x="133" y="145" text-anchor="middle" fill="var(--ink-soft)" font-family="Outfit, sans-serif" font-size="9" font-weight="500">Predictor (X)</text>
            <text x="16" y="68" text-anchor="middle" fill="var(--ink-soft)" font-family="Outfit, sans-serif" font-size="9" font-weight="500" transform="rotate(-90 16 68)">Response (Y)</text>
          </svg>
        </div>
      </div>
    </div>
    """


def preview_rumah_sakit() -> str:
    return """
    <div class="docked-window">
      <div class="app-nav">
        <div class="app-brand">
          <div class="app-mark">
            <svg width="10" height="10" viewBox="0 0 10 10" fill="none" xmlns="http://www.w3.org/2000/svg" aria-hidden="true">
              <rect x="4" y="1" width="2" height="8" rx="0.8" fill="var(--accent-on)"/>
              <rect x="1" y="4" width="8" height="2" rx="0.8" fill="var(--accent-on)"/>
            </svg>
          </div>
          <span class="app-brand-name">Hospital Records</span>
        </div>
        <div class="app-nav-links">
          <span>Overview</span>
          <span class="app-nav-active">Records</span>
          <span>Units</span>
        </div>
      </div>

      <div class="crud-bar">
        <div class="crud-search">
          <svg width="10" height="10" viewBox="0 0 12 12" fill="none" xmlns="http://www.w3.org/2000/svg" aria-hidden="true">
            <circle cx="5.2" cy="5.2" r="3.6" stroke="var(--ink-faint)" stroke-width="1.2"/>
            <line x1="8" y1="8" x2="10.6" y2="10.6" stroke="var(--ink-faint)" stroke-width="1.2" stroke-linecap="round"/>
          </svg>
          <div class="skel-bar" style="width: 82px; height: 5px;"></div>
        </div>
        <div class="crud-actions">
          <div class="btn-outline">
            <svg width="9" height="9" viewBox="0 0 10 10" fill="none" xmlns="http://www.w3.org/2000/svg" aria-hidden="true">
              <line x1="1" y1="2.5" x2="9" y2="2.5" stroke="currentColor" stroke-width="1.1" stroke-linecap="round"/>
              <line x1="2.5" y1="5" x2="7.5" y2="5" stroke="currentColor" stroke-width="1.1" stroke-linecap="round"/>
              <line x1="4" y1="7.5" x2="6" y2="7.5" stroke="currentColor" stroke-width="1.1" stroke-linecap="round"/>
            </svg>
            <span>Filter</span>
          </div>
          <div class="btn-primary">
            <span>+ Add Record</span>
          </div>
        </div>
      </div>

      <div class="crud-table-wrap">
        <div class="crud-thead">
          <span>Record ID</span>
          <span>Department</span>
          <span>Status</span>
          <span>Schedule</span>
        </div>

        <div class="crud-row">
          <div class="skel-bar strong" style="width: 48px;"></div>
          <div class="skel-bar strong" style="width: 88px;"></div>
          <div><span class="status-chip"><span class="status-dot"></span><span class="status-line"></span></span></div>
          <div class="sched-cell">
            <div class="skel-bar" style="width: 58px;"></div>
            <div class="row-ops"><span class="op-box"></span><span class="op-box"></span></div>
          </div>
        </div>

        <div class="crud-row">
          <div class="skel-bar strong" style="width: 42px;"></div>
          <div class="skel-bar" style="width: 74px;"></div>
          <div><span class="status-chip warm"><span class="status-dot"></span><span class="status-line"></span></span></div>
          <div class="sched-cell">
            <div class="skel-bar" style="width: 52px;"></div>
            <div class="row-ops"><span class="op-box"></span><span class="op-box"></span></div>
          </div>
        </div>

        <div class="crud-row">
          <div class="skel-bar strong" style="width: 50px;"></div>
          <div class="skel-bar strong" style="width: 96px;"></div>
          <div><span class="status-chip"><span class="status-dot"></span><span class="status-line"></span></span></div>
          <div class="sched-cell">
            <div class="skel-bar" style="width: 62px;"></div>
            <div class="row-ops"><span class="op-box"></span><span class="op-box"></span></div>
          </div>
        </div>

        <div class="crud-row">
          <div class="skel-bar strong" style="width: 44px;"></div>
          <div class="skel-bar" style="width: 80px;"></div>
          <div><span class="status-chip warm"><span class="status-dot"></span><span class="status-line"></span></span></div>
          <div class="sched-cell">
            <div class="skel-bar" style="width: 54px;"></div>
            <div class="row-ops"><span class="op-box"></span><span class="op-box"></span></div>
          </div>
        </div>
      </div>
    </div>
    """


def build_contact_sheet(card_slugs: list[str], out_png: Path):
    gap = 18
    pad = 24
    header_h = 34
    section_w = pad * 2 + CARD_W * 2 + gap
    section_h = pad + header_h + CARD_H * 2 + gap + pad

    sheet = Image.new("RGB", (section_w, section_h * 2), (255, 255, 255))
    draw = ImageDraw.Draw(sheet)

    try:
        label_font = ImageFont.truetype("segoeui.ttf", 15)
    except Exception:
        label_font = ImageFont.load_default()

    sections = [
        ("dark", (13, 17, 23), (250, 226, 198), "DARK THEME (#0D1117) - 2x2 CODE REPOSITORIES"),
        ("light", (255, 255, 255), (68, 87, 140), "LIGHT THEME (#FFFFFF) - 2x2 CODE REPOSITORIES"),
    ]

    for s_idx, (theme, bg_rgb, txt_rgb, heading) in enumerate(sections):
        y0 = s_idx * section_h
        draw.rectangle([0, y0, section_w, y0 + section_h], fill=bg_rgb)
        draw.text((pad, y0 + pad), heading, fill=txt_rgb, font=label_font)

        for idx, slug in enumerate(card_slugs):
            row = idx // 2
            col = idx % 2
            x = pad + col * (CARD_W + gap)
            y = y0 + pad + header_h + row * (CARD_H + gap)
            card_path = CARDS_DIR / f"{slug}-{theme}.webp"
            with Image.open(card_path) as im:
                rgba = im.convert("RGBA")
                sheet.paste(rgba, (x, y), rgba)

    out_png.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(out_png)


def main():
    CARDS_DIR.mkdir(parents=True, exist_ok=True)
    SCRATCH_DIR.mkdir(parents=True, exist_ok=True)

    if not ULAR_TANGGA_SRC.exists():
        raise FileNotFoundError(f"Missing source screenshot: {ULAR_TANGGA_SRC}")

    ular_uri = image_to_data_uri(ULAR_TANGGA_SRC)

    cards = [
        {
            "slug": "ular-tangga",
            "badge": "C#",
            "title": "Ular-Tangga-IPB",
            "label": "WebGL \u00b7 Live Demo",
            "preview": preview_ular_tangga(ular_uri),
            "extra_cls": "",
        },
        {
            "slug": "asah-data",
            "badge": "PY",
            "title": "Asah Data Analysis",
            "label": "Jupyter \u00b7 Python",
            "preview": preview_asah_data(),
            "extra_cls": "preview-grid-bg",
        },
        {
            "slug": "metkuan",
            "badge": "R",
            "title": "Project-Akhir-Metkuan",
            "label": "R \u00b7 Quantitative",
            "preview": preview_metkuan(),
            "extra_cls": "preview-grid-bg",
        },
        {
            "slug": "rumah-sakit",
            "badge": "PHP",
            "title": "rumah_sakit_crud",
            "label": "PHP \u00b7 CRUD App",
            "preview": preview_rumah_sakit(),
            "extra_cls": "preview-grid-bg",
        },
    ]

    temp_html = SCRATCH_DIR / "repo-card-render.html"
    temp_png = SCRATCH_DIR / "repo-card-render.png"

    with sync_playwright() as p:
        try:
            browser = p.chromium.launch(channel="msedge", headless=True)
        except Exception:
            browser = p.chromium.launch(headless=True)

        context = browser.new_context(
            viewport={"width": CARD_W, "height": CARD_H},
            device_scale_factor=1,
        )
        page = context.new_page()

        for card in cards:
            for theme in ("light", "dark"):
                html = render_card_html(
                    theme=theme,
                    preview_html=card["preview"],
                    badge_text=card["badge"],
                    title=card["title"],
                    right_label=card["label"],
                    preview_extra_class=card["extra_cls"],
                )
                temp_html.write_text(html, encoding="utf-8")
                page.goto(temp_html.as_uri(), wait_until="networkidle")
                page.evaluate("() => document.fonts.ready")
                page.wait_for_timeout(180)
                page.screenshot(path=str(temp_png), omit_background=True)

                out_webp = CARDS_DIR / f"{card['slug']}-{theme}.webp"
                with Image.open(temp_png) as img:
                    rgba = img.convert("RGBA")
                    corner_alpha = rgba.getpixel((0, 0))[3]
                    if corner_alpha != 0:
                        raise RuntimeError(
                            f"Expected transparent corner for {out_webp.name}, got alpha={corner_alpha}"
                        )
                    rgba.save(out_webp, format="WEBP", quality=WEBP_QUALITY, method=6)

                print(
                    f"RENDERED {out_webp.name}: {out_webp.stat().st_size} bytes "
                    f"(size={CARD_W}x{CARD_H}, corner_alpha=0)",
                    flush=True,
                )

        context.close()
        browser.close()

    build_contact_sheet([c["slug"] for c in cards], PREVIEW_PNG)
    print(f"PREVIEW_PNG={PREVIEW_PNG}", flush=True)


if __name__ == "__main__":
    main()
