from io import BytesIO
from pathlib import Path
import base64
from playwright.sync_api import sync_playwright
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parent.parent
CARDS_DIR = ROOT / "assets" / "cards"
WORK_SOURCES = Path(
    r"C:\Users\Ayubi\.gemini\antigravity\brain\fbeebaf0-ca9f-4917-bbf9-7aa8bb4898f9\scratch\work-sources"
)
PREVIEW_SHEET = Path(
    r"C:\Users\Ayubi\.gemini\antigravity\brain\c9a30089-f178-454d-8faa-ea3aaac6f443\product-cards-preview.png"
)

CARD_W = 540
CARD_H = 324
PREVIEW_H = 248
FOOTER_H = 76
WEBP_QUALITY = 86


def img_to_data_uri(path: Path) -> str:
    data = base64.b64encode(path.read_bytes()).decode("ascii")
    return f"data:image/png;base64,{data}"


def build_base_css() -> str:
    return f"""
    * {{ box-sizing: border-box; margin: 0; padding: 0; }}

    :root {{
      --outer-border: #D4B898;
      --footer-bg: #FAE2C6;
      --footer-border: #D4B898;
      --badge-bg: #44578C;
      --badge-text: #FAE2C6;
      --title-color: #44578C;
      --meta-color: #4A5B82;

      --canvas-start: #F5D5B0;
      --canvas-mid: #FAE2C6;
      --canvas-end: #FDF4E7;
      --surface: #FDF4E7;
      --surface-alt: #FAE2C6;
      --surface-elev: #FFFFFF;
      --ink: #44578C;
      --ink-soft: #4A5B82;
      --display: #44578C;
      --line: #D4B898;
      --line-soft: rgba(68, 87, 140, 0.16);
      --chip-bg: #EFE0CD;
      --chip-text: #44578C;
      --chip-active-bg: #44578C;
      --chip-active-text: #FAE2C6;
      --skel: rgba(68, 87, 140, 0.18);
      --skel-soft: rgba(68, 87, 140, 0.10);
      --glow: rgba(101, 124, 175, 0.16);
      --dot: rgba(68, 87, 140, 0.24);
      --shadow: 0 8px 22px rgba(68, 87, 140, 0.14);
      --shadow-front: 0 12px 28px rgba(42, 56, 94, 0.22);
    }}

    body[data-theme="dark"] {{
      --outer-border: #2F3C59;
      --footer-bg: #1D2538;
      --footer-border: #2F3C59;
      --badge-bg: #FAE2C6;
      --badge-text: #161C2B;
      --title-color: #FAE2C6;
      --meta-color: #9BB3E8;

      --canvas-start: #222D49;
      --canvas-mid: #161C2B;
      --canvas-end: #121724;
      --surface: #1D2538;
      --surface-alt: #25304A;
      --surface-elev: #212B42;
      --ink: #FAE2C6;
      --ink-soft: #9BB3E8;
      --display: #FAE2C6;
      --line: #2F3C59;
      --line-soft: rgba(155, 179, 232, 0.18);
      --chip-bg: #25304A;
      --chip-text: #C8D3EC;
      --chip-active-bg: #FAE2C6;
      --chip-active-text: #161C2B;
      --skel: rgba(155, 179, 232, 0.24);
      --skel-soft: rgba(155, 179, 232, 0.12);
      --glow: rgba(250, 226, 198, 0.08);
      --dot: rgba(155, 179, 232, 0.28);
      --shadow: 0 10px 24px rgba(5, 8, 16, 0.45);
      --shadow-front: 0 14px 32px rgba(4, 6, 14, 0.62);
    }}

    html, body {{
      width: {CARD_W}px;
      height: {CARD_H}px;
      overflow: hidden;
      background: transparent;
      font-family: 'Outfit', 'Segoe UI', -apple-system, BlinkMacSystemFont, sans-serif;
      -webkit-font-smoothing: antialiased;
    }}

    .card {{
      position: relative;
      width: {CARD_W}px;
      height: {CARD_H}px;
      border-radius: 14px;
      overflow: hidden;
      display: flex;
      flex-direction: column;
      background: var(--footer-bg);
    }}

    .card::after {{
      content: "";
      position: absolute;
      inset: 0;
      border-radius: 14px;
      border: 1.2px solid var(--outer-border);
      pointer-events: none;
      z-index: 20;
    }}

    .preview {{
      position: relative;
      width: 100%;
      height: {PREVIEW_H}px;
      flex: 0 0 {PREVIEW_H}px;
      overflow: hidden;
      background: linear-gradient(132deg, var(--canvas-start) 0%, var(--canvas-mid) 54%, var(--canvas-end) 100%);
    }}

    .preview-photo {{
      width: 100%;
      height: 100%;
      object-fit: cover;
      display: block;
    }}

    .footer {{
      width: 100%;
      height: {FOOTER_H}px;
      flex: 0 0 {FOOTER_H}px;
      background: var(--footer-bg);
      border-top: 1px solid var(--footer-border);
      padding: 0 20px;
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 12px;
      position: relative;
      z-index: 10;
    }}

    .footer-left {{
      display: flex;
      align-items: center;
      gap: 12px;
      min-width: 0;
    }}

    .badge {{
      width: 28px;
      height: 28px;
      flex: 0 0 28px;
      border-radius: 6px;
      background: var(--badge-bg);
      color: var(--badge-text);
      font-family: 'Outfit', sans-serif;
      font-size: 11px;
      font-weight: 700;
      letter-spacing: 0.04em;
      display: flex;
      align-items: center;
      justify-content: center;
      line-height: 1;
    }}

    .title {{
      font-family: 'Outfit', sans-serif;
      font-size: 16px;
      font-weight: 500;
      color: var(--title-color);
      line-height: 1.2;
      white-space: nowrap;
      overflow: hidden;
      text-overflow: ellipsis;
    }}

    .meta {{
      font-family: 'Outfit', sans-serif;
      font-size: 13px;
      font-weight: 400;
      color: var(--meta-color);
      line-height: 1.2;
      white-space: nowrap;
      flex-shrink: 0;
    }}

    /* Ambient editorial texture */
    .ambient-glow {{
      position: absolute;
      width: 300px;
      height: 220px;
      right: -50px;
      top: -60px;
      border-radius: 999px;
      background: radial-gradient(circle, var(--glow) 0%, transparent 70%);
      pointer-events: none;
    }}

    .ambient-dots {{
      position: absolute;
      inset: 0;
      background-image: radial-gradient(var(--line-soft) 1px, transparent 1px);
      background-size: 18px 18px;
      pointer-events: none;
    }}

    /* Card 3: IPB Preloved Marketplace UI */
    .mp-window {{
      position: absolute;
      left: 20px;
      right: 20px;
      top: 16px;
      bottom: -8px;
      background: var(--surface);
      border: 1px solid var(--line);
      border-radius: 10px 10px 0 0;
      box-shadow: var(--shadow);
      display: flex;
      flex-direction: column;
      overflow: hidden;
    }}

    .mp-topbar {{
      height: 30px;
      padding: 0 12px;
      border-bottom: 1px solid var(--line-soft);
      display: flex;
      align-items: center;
      justify-content: space-between;
      background: var(--surface-alt);
    }}

    .win-dots {{
      display: flex;
      align-items: center;
      gap: 5px;
    }}

    .win-dot {{
      width: 6px;
      height: 6px;
      border-radius: 999px;
      background: var(--dot);
    }}

    .mp-brand {{
      font-family: 'Instrument Serif', Georgia, serif;
      font-size: 15px;
      color: var(--display);
      letter-spacing: 0.01em;
    }}

    .mp-tag {{
      font-size: 9.5px;
      font-weight: 500;
      color: var(--ink-soft);
      padding: 2px 7px;
      border-radius: 999px;
      border: 1px solid var(--line-soft);
      background: var(--surface);
    }}

    .mp-body {{
      padding: 10px 14px 12px;
      display: flex;
      flex-direction: column;
      gap: 9px;
      flex: 1;
    }}

    .mp-search-row {{
      display: flex;
      align-items: center;
      gap: 8px;
    }}

    .mp-search {{
      flex: 1;
      height: 28px;
      border-radius: 7px;
      border: 1px solid var(--line);
      background: var(--surface-elev);
      padding: 0 10px;
      display: flex;
      align-items: center;
      gap: 7px;
    }}

    .mp-search-text {{
      font-size: 10.5px;
      font-weight: 400;
      color: var(--ink-soft);
    }}

    .mp-chips {{
      display: flex;
      align-items: center;
      gap: 6px;
    }}

    .mp-chip {{
      font-size: 10px;
      font-weight: 500;
      padding: 3px 9px;
      border-radius: 999px;
      background: var(--chip-bg);
      color: var(--chip-text);
      border: 1px solid var(--line-soft);
    }}

    .mp-chip.active {{
      background: var(--chip-active-bg);
      color: var(--chip-active-text);
      border-color: transparent;
    }}

    .mp-grid {{
      display: grid;
      grid-template-columns: repeat(3, 1fr);
      gap: 10px;
      flex: 1;
    }}

    .mp-item {{
      background: var(--surface-elev);
      border: 1px solid var(--line-soft);
      border-radius: 8px;
      padding: 7px;
      display: flex;
      flex-direction: column;
      gap: 6px;
    }}

    .mp-thumb {{
      height: 76px;
      border-radius: 6px;
      background: var(--surface-alt);
      border: 1px solid var(--line-soft);
      display: flex;
      align-items: center;
      justify-content: center;
    }}

    .mp-item-title {{
      font-size: 10.5px;
      font-weight: 500;
      color: var(--ink);
      line-height: 1.15;
      white-space: nowrap;
      overflow: hidden;
      text-overflow: ellipsis;
    }}

    .mp-item-meta {{
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 6px;
    }}

    .mp-item-cat {{
      font-size: 9px;
      font-weight: 400;
      color: var(--ink-soft);
    }}

    .skel-bar {{
      height: 5px;
      border-radius: 999px;
      background: var(--skel);
    }}

    .skel-bar.soft {{
      background: var(--skel-soft);
    }}

    /* Card 4: Dual Platform UI */
    .dual-frame {{
      position: absolute;
      background: var(--surface);
      border: 1px solid var(--line);
      border-radius: 10px;
      overflow: hidden;
      display: flex;
      flex-direction: column;
    }}

    .dual-back {{
      left: 18px;
      top: 15px;
      width: 292px;
      height: 216px;
      box-shadow: var(--shadow);
      z-index: 2;
    }}

    .dual-front {{
      right: 18px;
      top: 48px;
      width: 298px;
      height: 206px;
      box-shadow: var(--shadow-front);
      z-index: 4;
    }}

    .browser-bar {{
      height: 26px;
      padding: 0 10px;
      background: var(--surface-alt);
      border-bottom: 1px solid var(--line-soft);
      display: flex;
      align-items: center;
      gap: 8px;
    }}

    .url-pill {{
      flex: 1;
      height: 16px;
      border-radius: 4px;
      background: var(--surface);
      border: 1px solid var(--line-soft);
      padding: 0 7px;
      display: flex;
      align-items: center;
      font-size: 9.5px;
      font-weight: 500;
      color: var(--ink);
      letter-spacing: 0.01em;
    }}

    .ormawa-body {{
      padding: 11px 12px;
      display: flex;
      flex-direction: column;
      gap: 9px;
      flex: 1;
    }}

    .ormawa-hero {{
      background: var(--surface-alt);
      border: 1px solid var(--line-soft);
      border-radius: 7px;
      padding: 9px 10px;
      display: flex;
      flex-direction: column;
      gap: 5px;
    }}

    .ormawa-kicker {{
      font-size: 8.5px;
      font-weight: 600;
      letter-spacing: 0.07em;
      text-transform: uppercase;
      color: var(--ink-soft);
    }}

    .ormawa-heading {{
      font-family: 'Instrument Serif', Georgia, serif;
      font-size: 18px;
      line-height: 1.05;
      color: var(--display);
    }}

    .ormawa-cols {{
      display: grid;
      grid-template-columns: 1fr 1fr;
      gap: 8px;
    }}

    .ormawa-card {{
      background: var(--surface-elev);
      border: 1px solid var(--line-soft);
      border-radius: 7px;
      padding: 8px;
      display: flex;
      flex-direction: column;
      gap: 6px;
    }}

    .ormawa-card-head {{
      display: flex;
      align-items: center;
      gap: 6px;
    }}

    .avatar-dot {{
      width: 16px;
      height: 16px;
      border-radius: 999px;
      background: var(--chip-bg);
      border: 1px solid var(--line-soft);
      flex: 0 0 16px;
    }}

    .ormawa-card-label {{
      font-size: 9.5px;
      font-weight: 500;
      color: var(--ink);
    }}

    .sakar-body {{
      padding: 10px 12px;
      display: flex;
      flex-direction: column;
      gap: 8px;
      flex: 1;
    }}

    .sakar-head {{
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 8px;
    }}

    .sakar-title {{
      font-family: 'Instrument Serif', Georgia, serif;
      font-size: 17px;
      line-height: 1.05;
      color: var(--display);
    }}

    .area-chips {{
      display: flex;
      align-items: center;
      gap: 5px;
    }}

    .area-chip {{
      font-size: 9px;
      font-weight: 500;
      padding: 2px 7px;
      border-radius: 999px;
      background: var(--chip-bg);
      color: var(--chip-text);
      border: 1px solid var(--line-soft);
    }}

    .area-chip.active {{
      background: var(--chip-active-bg);
      color: var(--chip-active-text);
      border-color: transparent;
    }}

    .kos-grid {{
      display: grid;
      grid-template-columns: 1fr 1fr;
      gap: 8px;
      flex: 1;
    }}

    .kos-card {{
      background: var(--surface-elev);
      border: 1px solid var(--line-soft);
      border-radius: 7px;
      padding: 7px;
      display: flex;
      flex-direction: column;
      gap: 6px;
    }}

    .kos-thumb {{
      height: 60px;
      border-radius: 5px;
      background: var(--surface-alt);
      border: 1px solid var(--line-soft);
      display: flex;
      align-items: center;
      justify-content: center;
      position: relative;
    }}

    .kos-badge {{
      position: absolute;
      left: 5px;
      top: 5px;
      font-size: 8px;
      font-weight: 600;
      padding: 1.5px 6px;
      border-radius: 999px;
      background: var(--chip-active-bg);
      color: var(--chip-active-text);
    }}

    .kos-lines {{
      display: flex;
      flex-direction: column;
      gap: 4px;
    }}
    """


def build_ipb_preloved_preview() -> str:
    return """
    <div class="ambient-dots"></div>
    <div class="ambient-glow"></div>
    <div class="mp-window">
      <div class="mp-topbar">
        <div class="win-dots">
          <span class="win-dot"></span>
          <span class="win-dot"></span>
          <span class="win-dot"></span>
        </div>
        <div class="mp-brand">IPB Preloved</div>
        <div class="mp-tag">Campus Exchange</div>
      </div>
      <div class="mp-body">
        <div class="mp-search-row">
          <div class="mp-search">
            <svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.1" stroke-linecap="round" stroke-linejoin="round" style="color: var(--ink-soft); flex: 0 0 auto;">
              <circle cx="11" cy="11" r="7"></circle>
              <line x1="20" y1="20" x2="16.2" y2="16.2"></line>
            </svg>
            <span class="mp-search-text">Search campus items...</span>
          </div>
          <div class="mp-chips">
            <span class="mp-chip active">Books</span>
            <span class="mp-chip">Electronics</span>
            <span class="mp-chip">Dorm</span>
          </div>
        </div>
        <div class="mp-grid">
          <div class="mp-item">
            <div class="mp-thumb">
              <svg width="36" height="36" viewBox="0 0 36 36" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" style="color: var(--ink);">
                <path d="M7 8.5C7 7.1 8.1 6 9.5 6H27V29H9.5C8.1 29 7 27.9 7 26.5V8.5Z"></path>
                <path d="M7 25.5C7 24.4 7.9 23.5 9 23.5H27"></path>
                <path d="M13 6V15L16 13L19 15V6"></path>
                <line x1="12" y1="19" x2="22" y2="19" stroke-opacity="0.55"></line>
              </svg>
            </div>
            <div class="mp-item-title">Calculus Textbook</div>
            <div class="mp-item-meta">
              <span class="mp-item-cat">Books</span>
              <span class="skel-bar" style="width: 38px;"></span>
            </div>
            <div class="skel-bar soft" style="width: 68%;"></div>
          </div>
          <div class="mp-item">
            <div class="mp-thumb">
              <svg width="36" height="36" viewBox="0 0 36 36" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" style="color: var(--ink);">
                <path d="M11 29H25"></path>
                <path d="M14 29L18 19L13 13"></path>
                <path d="M13 13L21 8L25 14L17 18L13 13Z"></path>
                <line x1="22" y1="16.5" x2="24.5" y2="20" stroke-opacity="0.5"></line>
                <line x1="18.5" y1="18.5" x2="20" y2="22" stroke-opacity="0.5"></line>
              </svg>
            </div>
            <div class="mp-item-title">Desk Lamp</div>
            <div class="mp-item-meta">
              <span class="mp-item-cat">Dorm</span>
              <span class="skel-bar" style="width: 34px;"></span>
            </div>
            <div class="skel-bar soft" style="width: 60%;"></div>
          </div>
          <div class="mp-item">
            <div class="mp-thumb">
              <svg width="36" height="36" viewBox="0 0 36 36" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" style="color: var(--ink);">
                <rect x="6" y="9" width="24" height="18" rx="2.5"></rect>
                <rect x="9.5" y="12.5" width="14" height="11" rx="1" stroke-opacity="0.55"></rect>
                <circle cx="26.8" cy="15" r="0.9" fill="currentColor"></circle>
                <circle cx="26.8" cy="18" r="0.9" fill="currentColor"></circle>
                <circle cx="26.8" cy="21" r="0.9" fill="currentColor"></circle>
                <path d="M14 20.5L21.5 13"></path>
              </svg>
            </div>
            <div class="mp-item-title">Drawing Tablet</div>
            <div class="mp-item-meta">
              <span class="mp-item-cat">Electronics</span>
              <span class="skel-bar" style="width: 30px;"></span>
            </div>
            <div class="skel-bar soft" style="width: 72%;"></div>
          </div>
        </div>
      </div>
    </div>
    """


def build_ormawa_sakarsakos_preview() -> str:
    return """
    <div class="ambient-dots"></div>
    <div class="ambient-glow"></div>

    <div class="dual-frame dual-back">
      <div class="browser-bar">
        <div class="win-dots">
          <span class="win-dot"></span>
          <span class="win-dot"></span>
          <span class="win-dot"></span>
        </div>
        <div class="url-pill">OrmawaEksekutif.com</div>
      </div>
      <div class="ormawa-body">
        <div class="ormawa-hero">
          <span class="ormawa-kicker">Organization Cabinet Profile</span>
          <div class="ormawa-heading">Ormawa Eksekutif PKU IPB</div>
          <div class="skel-bar" style="width: 78%;"></div>
          <div class="skel-bar soft" style="width: 54%;"></div>
        </div>
        <div class="ormawa-cols">
          <div class="ormawa-card">
            <div class="ormawa-card-head">
              <span class="avatar-dot"></span>
              <span class="ormawa-card-label">Cabinet</span>
            </div>
            <div class="skel-bar" style="width: 82%;"></div>
            <div class="skel-bar soft" style="width: 60%;"></div>
          </div>
          <div class="ormawa-card">
            <div class="ormawa-card-head">
              <span class="avatar-dot"></span>
              <span class="skel-bar" style="width: 58px;"></span>
            </div>
            <div class="skel-bar" style="width: 76%;"></div>
            <div class="skel-bar soft" style="width: 52%;"></div>
          </div>
        </div>
      </div>
    </div>

    <div class="dual-frame dual-front">
      <div class="browser-bar">
        <div class="win-dots">
          <span class="win-dot"></span>
          <span class="win-dot"></span>
          <span class="win-dot"></span>
        </div>
        <div class="url-pill">Sakarsakos.com</div>
      </div>
      <div class="sakar-body">
        <div class="sakar-head">
          <div class="sakar-title">Student Kos Directory</div>
          <div class="area-chips">
            <span class="area-chip active">Dramaga</span>
            <span class="area-chip">Babakan</span>
          </div>
        </div>
        <div class="kos-grid">
          <div class="kos-card">
            <div class="kos-thumb">
              <span class="kos-badge">Dramaga</span>
              <svg width="30" height="30" viewBox="0 0 32 32" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" style="color: var(--ink); margin-top: 8px;">
                <path d="M5 15L16 6L27 15"></path>
                <path d="M8 13V26H24V13"></path>
                <rect x="13.5" y="18" width="5" height="8"></rect>
              </svg>
            </div>
            <div class="kos-lines">
              <div class="skel-bar" style="width: 80%;"></div>
              <div class="skel-bar soft" style="width: 55%;"></div>
            </div>
          </div>
          <div class="kos-card">
            <div class="kos-thumb">
              <span class="kos-badge">Babakan</span>
              <svg width="30" height="30" viewBox="0 0 32 32" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" style="color: var(--ink); margin-top: 8px;">
                <rect x="7" y="8" width="18" height="18" rx="1.5"></rect>
                <line x1="16" y1="8" x2="16" y2="26" stroke-opacity="0.55"></line>
                <line x1="7" y1="16" x2="25" y2="16" stroke-opacity="0.55"></line>
                <path d="M11 26V21H14V26"></path>
              </svg>
            </div>
            <div class="kos-lines">
              <div class="skel-bar" style="width: 74%;"></div>
              <div class="skel-bar soft" style="width: 48%;"></div>
            </div>
          </div>
        </div>
      </div>
    </div>
    """


def build_card_html(card: dict, theme: str) -> str:
    return f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=Instrument+Serif&family=Outfit:wght@300;400;500;600;700&display=swap" rel="stylesheet">
  <style>{build_base_css()}</style>
</head>
<body data-theme="{theme}">
  <div class="card">
    <div class="preview">
      {card["preview_html"]}
    </div>
    <div class="footer">
      <div class="footer-left">
        <div class="badge">{card["badge"]}</div>
        <div class="title">{card["title"]}</div>
      </div>
      <div class="meta">{card["meta"]}</div>
    </div>
  </div>
</body>
</html>
"""


def build_contact_sheet(slugs: list[str]) -> Path:
    pad = 24
    gap = 18
    header_h = 34
    grid_w = CARD_W * 2 + gap
    grid_h = CARD_H * 2 + gap
    section_h = header_h + grid_h + pad * 2
    sheet_w = grid_w + pad * 2
    sheet_h = section_h * 2

    sheet = Image.new("RGB", (sheet_w, sheet_h), (13, 17, 23))
    draw = ImageDraw.Draw(sheet)

    sections = [
        ("dark", (13, 17, 23), (250, 226, 198), 0),
        ("light", (255, 255, 255), (68, 87, 140), section_h),
    ]

    for theme, bg_rgb, label_rgb, y_off in sections:
        draw.rectangle([0, y_off, sheet_w, y_off + section_h], fill=bg_rgb)
        draw.text(
            (pad, y_off + 14),
            f"PRODUCT & UI/UX CARDS ({theme.upper()} ON #{bg_rgb[0]:02X}{bg_rgb[1]:02X}{bg_rgb[2]:02X})",
            fill=label_rgb,
        )
        for idx, slug in enumerate(slugs):
            webp_path = CARDS_DIR / f"{slug}-{theme}.webp"
            card_im = Image.open(webp_path).convert("RGBA")
            row = idx // 2
            col = idx % 2
            x = pad + col * (CARD_W + gap)
            y = y_off + pad + header_h + row * (CARD_H + gap)
            sheet.paste(card_im, (x, y), card_im)
            card_im.close()

    PREVIEW_SHEET.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(PREVIEW_SHEET, format="PNG")
    return PREVIEW_SHEET


def main():
    CARDS_DIR.mkdir(parents=True, exist_ok=True)

    taniplus_uri = img_to_data_uri(WORK_SOURCES / "taniplus-banner.png")
    studentorientation_uri = img_to_data_uri(WORK_SOURCES / "studentorientation-hero.png")

    cards = [
        {
            "slug": "taniplus",
            "badge": "UI",
            "title": "TaniPlus",
            "meta": "Garuda Hacks 7.0",
            "preview_html": (
                f'<img class="preview-photo" src="{taniplus_uri}" '
                'style="object-position: center 50%;" alt="TaniPlus">'
            ),
        },
        {
            "slug": "studentorientation",
            "badge": "UI",
            "title": "StudentOrientation & MySOC",
            "meta": "OMB IPB 63",
            "preview_html": (
                f'<img class="preview-photo" src="{studentorientation_uri}" '
                'style="object-position: center top;" alt="StudentOrientation">'
            ),
        },
        {
            "slug": "ipb-preloved",
            "badge": "UX",
            "title": "IPB Preloved",
            "meta": "Campus Marketplace",
            "preview_html": build_ipb_preloved_preview(),
        },
        {
            "slug": "ormawa-sakarsakos",
            "badge": "UX",
            "title": "OrmawaEksekutif & Sakarsakos",
            "meta": "PKU IPB \u00b7 2025",
            "preview_html": build_ormawa_sakarsakos_preview(),
        },
    ]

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
                html = build_card_html(card, theme)
                page.set_content(html, wait_until="networkidle")
                page.evaluate("() => document.fonts.ready")
                page.wait_for_timeout(180)

                png_bytes = page.screenshot(omit_background=True)
                img = Image.open(BytesIO(png_bytes)).convert("RGBA")
                out_path = CARDS_DIR / f"{card['slug']}-{theme}.webp"
                img.save(out_path, format="WEBP", quality=WEBP_QUALITY, method=6)

                corner_alpha = [
                    img.getpixel((0, 0))[3],
                    img.getpixel((CARD_W - 1, 0))[3],
                    img.getpixel((0, CARD_H - 1))[3],
                    img.getpixel((CARD_W - 1, CARD_H - 1))[3],
                ]
                img.close()
                print(
                    f"RENDERED {out_path.name}: {out_path.stat().st_size} bytes, "
                    f"size={CARD_W}x{CARD_H}, corner_alpha={corner_alpha}",
                    flush=True,
                )

        context.close()
        browser.close()

    sheet_path = build_contact_sheet([c["slug"] for c in cards])
    print(f"PREVIEW_SHEET={sheet_path}", flush=True)


if __name__ == "__main__":
    main()
