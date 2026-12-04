#!/usr/bin/env python3
"""Initialize a per-game local Component Library + Living Component Gym (game-ui-kit v1.0).

Emits a zero-dependency, token-driven `ui-kit/` directory inside a game project:
  - tokens.dtcg.json   (W3C DTCG 2025.10 design tokens)
  - tokens.css         (CSS custom properties --gp-*)
  - kit.css            (Shared token-driven component styles)
  - base.js            (10 Base Primitives: <gp-button> .. <gp-toast>)
  - organisms.js       (Genre-matched Advanced Gameplay Organisms)
  - kit.manifest.json  (Machine-checkable manifest for AI agents & tooling)
  - component-gym.html (Interactive Component Gym / Storybook for Games)
  - Optional engine exports (--export-engine godot|unity|unreal|all)

Usage:
  python3 scripts/init_kit.py --name "Neon Veil" --theme cyberpunk-noir --genre cyberpunk-rpg --out ./ui-kit --export-engine all
"""
import argparse
import json
import os
import re
import shutil
import sys
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent
ROOT_DIR = SCRIPT_DIR.parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

import export_engine_tokens  # noqa: E402

THEMES = [
    "cyberpunk-noir",
    "hextech-brass",
    "dark-fantasy",
    "underworld-occult",
    "sci-fi-glass",
    "arcade-chunky",
]

GENRE_ORGANISMS = {
    "cyberpunk-rpg": ["stat-inspector", "dialogue-stack", "holocall", "quickhack-scanner", "confirm-modal"],
    "auto-battler": ["shop-card", "stat-inspector", "confirm-modal"],
    "action-rpg": ["stat-inspector", "dialogue-stack", "confirm-modal"],
    "roguelike": ["stat-inspector", "shop-card", "dialogue-stack", "confirm-modal"],
    "card-battler": ["shop-card", "confirm-modal"],
    "shooter": ["quickhack-scanner", "stat-inspector", "confirm-modal"],
    "universal": ["stat-inspector", "dialogue-stack", "holocall", "quickhack-scanner", "shop-card", "confirm-modal"],
}

PRIMITIVE_META = [
    {"tag": "gp-button", "name": "GameButton", "variants": ["primary", "secondary", "danger", "ghost"], "states": ["rest", "hover", "pressed", "focused", "disabled", "busy"]},
    {"tag": "gp-panel", "name": "ChromePanel", "variants": ["default", "accent", "danger"], "states": ["rest"]},
    {"tag": "gp-meter", "name": "VitalMeter", "variants": ["hp", "xp", "ram", "capacity", "vertical"], "states": ["normal", "warn", "empty", "full"]},
    {"tag": "gp-currency", "name": "CurrencyCounter", "variants": ["primary", "info"], "states": ["rest", "delta-pop", "max-digits"]},
    {"tag": "gp-slot", "name": "ItemSlot", "variants": ["tier1", "tier2", "tier3", "tier4", "tier5"], "states": ["rest", "selected", "equipped", "cooldown", "locked"]},
    {"tag": "gp-glyph", "name": "InputGlyph", "variants": ["kb", "xbox", "ps", "touch"], "states": ["reactive"]},
    {"tag": "gp-tabs", "name": "TabRail", "variants": ["horizontal", "vertical"], "states": ["rest", "active", "focused"]},
    {"tag": "gp-tag", "name": "StatusTag", "variants": ["tier1", "tier2", "tier3", "tier4", "tier5", "check-ok", "check-locked", "story", "intel", "danger"], "states": ["rest"]},
    {"tag": "gp-control", "name": "GameControl", "variants": ["toggle", "slider", "stepper"], "states": ["rest", "changed", "focused"]},
    {"tag": "gp-toast", "name": "ToastBanner", "variants": ["primary", "danger"], "states": ["hidden", "show"]},
]

ORGANISM_META = {
    "stat-inspector": {"tag": "gp-stat-inspector", "name": "StatDeltaInspector", "composedFrom": ["gp-panel", "gp-tag", "gp-button"]},
    "dialogue-stack": {"tag": "gp-dialogue-stack", "name": "BranchingDialogueStack", "composedFrom": ["gp-tag", "gp-glyph"]},
    "holocall": {"tag": "gp-holocall", "name": "HolocallFeed", "composedFrom": ["gp-panel"]},
    "quickhack-scanner": {"tag": "gp-quickhack-scanner", "name": "OpticalQuickhackScanner", "composedFrom": ["gp-panel", "gp-meter", "gp-tag"]},
    "shop-card": {"tag": "gp-shop-card", "name": "CostCodedShopCard", "composedFrom": ["gp-tag", "gp-currency"]},
    "confirm-modal": {"tag": "gp-confirm-modal", "name": "ConfirmModal", "composedFrom": ["gp-panel", "gp-button", "gp-glyph"]},
}


def extract_organisms_js(selected_keys: list) -> str:
    src = (ROOT_DIR / "templates" / "kit_organisms.js").read_text(encoding="utf-8")
    blocks = []
    for k in selected_keys:
        m = re.search(rf"/\* @ORGANISM:{re.escape(k)} \*/.*?/\* @END:{re.escape(k)} \*/", src, re.S)
        if m:
            blocks.append("  " + m.group(0).strip())
    header = "/* game-ui-kit v1.0 — Generated Tier 2 Organisms */\n(function () {\n"
    return header + "\n\n".join(blocks) + "\n})();\n"


def load_all_theme_css_blocks() -> str:
    blocks = []
    for tid in THEMES:
        tok = json.loads((ROOT_DIR / "templates" / "tokens" / f"{tid}.json").read_text(encoding="utf-8"))
        blocks.append(export_engine_tokens.to_css(tok, selector=f':root[data-theme="{tid}"]'))
    return "\n".join(blocks)


def render_gym_html(game_name: str, default_theme: str, genre: str, organisms: list, inline_assets: bool = False, out_dir: Path = None) -> str:
    all_themes_css = load_all_theme_css_blocks()
    if inline_assets:
        kit_css = (ROOT_DIR / "templates" / "kit_styles.css").read_text(encoding="utf-8")
        base_js = (ROOT_DIR / "templates" / "kit_base.js").read_text(encoding="utf-8")
        org_js = extract_organisms_js(organisms)
        style_inc = f"<style>\n{all_themes_css}\n{kit_css}\n</style>"
        script_inc = f"<script>\n{base_js}\n{org_js}\n</script>"
    else:
        style_inc = f'<link rel="stylesheet" href="tokens.css">\n<link rel="stylesheet" href="kit.css">\n<style>\n{all_themes_css}\n</style>'
        script_inc = '<script src="base.js"></script>\n<script src="organisms.js"></script>'

    org_cards = []
    if "stat-inspector" in organisms:
        org_cards.append("""
        <div class="gym-card">
          <div class="gym-card-meta"><span>&lt;gp-stat-inspector&gt;</span><span>Equipped vs. Inspected Stat Deltas</span></div>
          <gp-stat-inspector id="demoInspector"></gp-stat-inspector>
        </div>""")
    if "dialogue-stack" in organisms:
        org_cards.append("""
        <div class="gym-card">
          <div class="gym-card-meta"><span>&lt;gp-dialogue-stack&gt;</span><span>Story vs. Intel + Attribute Checks</span></div>
          <gp-dialogue-stack id="demoDialogue"></gp-dialogue-stack>
        </div>""")
    if "holocall" in organisms:
        org_cards.append("""
        <div class="gym-card">
          <div class="gym-card-meta"><span>&lt;gp-holocall&gt;</span><span>Comms Portrait + Live Equalizer</span></div>
          <div style="display:flex;gap:14px;flex-wrap:wrap;align-items:flex-end">
            <gp-holocall speaker="VEX" role="KABUKI FIXER"></gp-holocall>
            <gp-holocall speaker="KAIRO" role="NETRUNNER"></gp-holocall>
          </div>
        </div>""")
    if "quickhack-scanner" in organisms:
        org_cards.append("""
        <div class="gym-card gym-span-2">
          <div class="gym-card-meta"><span>&lt;gp-quickhack-scanner&gt;</span><span>Optical Quickhack Queue + Target Data Dossier</span></div>
          <gp-quickhack-scanner target="MILITECH ENFORCER"></gp-quickhack-scanner>
        </div>""")
    if "shop-card" in organisms:
        org_cards.append("""
        <div class="gym-card">
          <div class="gym-card-meta"><span>&lt;gp-shop-card&gt;</span><span>Cost-Coded Shop + 2-Star Pair Shimmer</span></div>
          <div style="display:grid;grid-template-columns:1fr 1fr;gap:10px">
            <gp-shop-card name="MELINOE" cost="4" traits="Arcane, Vanguard" pair-ready></gp-shop-card>
            <gp-shop-card name="KAIRO" cost="5" traits="Netrunner, Blade"></gp-shop-card>
          </div>
        </div>""")
    if "confirm-modal" in organisms:
        org_cards.append("""
        <div class="gym-card">
          <div class="gym-card-meta"><span>&lt;gp-confirm-modal&gt;</span><span>L4 Blocking Destructive Guard + Esc</span></div>
          <p style="font-size:13px;color:var(--gp-ink-muted);margin-bottom:10px">Tests focus trap, safe Cancel default focus, Esc dismiss, and destructive confirmation toast.</p>
          <gp-button id="openModalBtn" variant="danger" action="confirm" label="OPEN DESTRUCTIVE CONFIRM"></gp-button>
          <gp-confirm-modal id="demoModal"></gp-confirm-modal>
        </div>""")

    theme_buttons = "\n".join(
        f'          <button class="gym-pill {"active" if t == default_theme else ""}" type="button" data-theme-pick="{t}">{t}</button>'
        for t in THEMES
    )

    return f"""<!doctype html>
<html lang="en" data-theme="{default_theme}" data-input="kb">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>{game_name} — Component Gym (game-ui-kit v1.0)</title>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Cinzel:wght@600;700&family=Chakra+Petch:wght@600;700&family=Rajdhani:wght@600;700&family=Inter:wght@400;500;600;700&family=JetBrains+Mono:wght@500;700;800&display=optional">
{style_inc}
<style>
  html, body {{
    margin: 0; padding: 0; min-height: 100%;
    background: var(--gp-bg); color: var(--gp-ink);
    font-family: var(--gp-font-body); font-size: 14px; line-height: 1.45;
  }}
  .gym-shell {{ max-width: 1400px; margin: 0 auto; padding: 18px 20px 56px; }}
  .gym-header {{
    display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between; gap: 14px;
    padding: 14px 18px; margin-bottom: 16px;
    background: var(--gp-surface); border-top: 2px solid var(--gp-border); border-bottom: 1px solid var(--gp-border-muted);
  }}
  .gym-brand {{ display: flex; flex-direction: column; gap: 2px; }}
  .gym-title {{ font-family: var(--gp-font-display); font-size: 22px; font-weight: 700; letter-spacing: 0.08em; color: var(--gp-primary); text-transform: uppercase; }}
  .gym-sub {{ font-family: var(--gp-font-mono); font-size: 11px; color: var(--gp-info); letter-spacing: 0.06em; }}
  .gym-toolbar {{
    display: flex; flex-wrap: wrap; gap: 10px; align-items: center;
    padding: 10px 14px; margin-bottom: 20px;
    background: var(--gp-well); border: 1px solid var(--gp-border-muted);
  }}
  .gym-group {{ display: flex; flex-wrap: wrap; align-items: center; gap: 6px; }}
  .gym-group-lbl {{ font-family: var(--gp-font-mono); font-size: 10.5px; font-weight: 800; color: var(--gp-ink-muted); letter-spacing: 0.08em; margin-right: 4px; }}
  .gym-pill {{
    min-height: 34px; padding: 0 10px; cursor: pointer;
    font-family: var(--gp-font-mono); font-size: 11px; font-weight: 700;
    background: var(--gp-panel); color: var(--gp-ink-muted);
    border: 1px solid var(--gp-border-muted);
  }}
  .gym-pill:hover {{ color: var(--gp-ink); border-color: var(--gp-info); }}
  .gym-pill.active {{ background: var(--gp-primary); color: var(--gp-primary-ink); border-color: var(--gp-primary); }}
  .gym-sec-title {{
    font-family: var(--gp-font-display); font-size: 18px; font-weight: 700;
    letter-spacing: 0.1em; text-transform: uppercase; color: var(--gp-info);
    margin: 22px 0 12px; padding-bottom: 6px; border-bottom: 1px solid var(--gp-border-muted);
  }}
  .gym-grid {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(310px, 1fr)); gap: 14px; }}
  .gym-span-2 {{ grid-column: span 2; }}
  .gym-card {{
    padding: 14px; background: var(--gp-surface);
    border: 1px solid var(--gp-border-muted);
    display: flex; flex-direction: column; gap: 12px;
  }}
  .gym-card-meta {{
    display: flex; justify-content: space-between; gap: 8px;
    font-family: var(--gp-font-mono); font-size: 11px; color: var(--gp-ink-muted);
    border-bottom: 1px solid var(--gp-border-muted); padding-bottom: 6px;
  }}
  .gym-card-meta span:first-child {{ color: var(--gp-primary); font-weight: 800; }}
  .gym-row {{ display: flex; flex-wrap: wrap; gap: 8px; align-items: center; }}
  .gym-stack {{ display: flex; flex-direction: column; gap: 8px; }}

  /* Perceptual QA Filters */
  .qa-greyscale {{ filter: grayscale(1); }}
  .qa-squint {{ filter: blur(4px); }}
  .qa-cvd {{ filter: url(#gpDeuteranopia); }}

  @media (max-width: 740px) {{
    .gym-shell {{ padding: 10px 10px 44px; }}
    .gym-grid {{ grid-template-columns: 1fr; }}
    .gym-span-2 {{ grid-column: span 1; }}
  }}
</style>
</head>
<body class="gp-root">
<svg width="0" height="0" style="position:absolute" aria-hidden="true">
  <filter id="gpDeuteranopia">
    <feColorMatrix type="matrix" values="0.367 0.861 -0.228 0 0  0.280 0.673 0.047 0 0  -0.012 0.043 0.969 0 0  0 0 0 1 0"/>
  </filter>
</svg>
<gp-toast></gp-toast>

<div class="gym-shell" id="gymCanvas">
  <header class="gym-header">
    <div class="gym-brand">
      <h1 class="gym-title">{game_name} // COMPONENT GYM</h1>
      <span class="gym-sub">GAME-UI-KIT v1.0 · GENRE: {genre.upper()} · 10 BASE PRIMITIVES + {len(organisms)} ORGANISMS</span>
    </div>
    <div class="gym-row">
      <gp-currency id="gymCurrency" label="EDDIES" symbol="€§" value="1480"></gp-currency>
      <gp-button id="addCashBtn" variant="secondary" action="interact" label="+350"></gp-button>
    </div>
  </header>

  <section class="gym-toolbar" aria-label="Component Gym QA Controls">
    <div class="gym-group">
      <span class="gym-group-lbl">THEME</span>
{theme_buttons}
    </div>
    <div class="gym-group">
      <span class="gym-group-lbl">INPUT</span>
      <button class="gym-pill active" type="button" data-input-mode="kb">KB/Mouse</button>
      <button class="gym-pill" type="button" data-input-mode="xbox">Xbox</button>
      <button class="gym-pill" type="button" data-input-mode="ps">PlayStation</button>
      <button class="gym-pill" type="button" data-input-mode="touch">Touch</button>
    </div>
    <div class="gym-group">
      <span class="gym-group-lbl">QA</span>
      <button class="gym-pill" type="button" id="gymStressBtn">+50% Stress / 999,999</button>
      <button class="gym-pill active" type="button" data-qa="none">Normal</button>
      <button class="gym-pill" type="button" data-qa="greyscale">Greyscale</button>
      <button class="gym-pill" type="button" data-qa="cvd">Deuteranopia</button>
      <button class="gym-pill" type="button" data-qa="squint">Squint</button>
    </div>
  </section>

  <h2 class="gym-sec-title">Tier 1 — Base Primitives (10)</h2>
  <div class="gym-grid">
    <div class="gym-card">
      <div class="gym-card-meta"><span>&lt;gp-button&gt; + &lt;gp-glyph&gt;</span><span>States + Double-Press Guard</span></div>
      <div class="gym-stack">
        <gp-button id="demoPrimaryBtn" variant="primary" action="confirm" block label="INSTALL CHROME"></gp-button>
        <div class="gym-row">
          <gp-button variant="secondary" action="scan" label="SCANNER"></gp-button>
          <gp-button variant="danger" action="cancel" label="ABORT"></gp-button>
          <gp-button variant="ghost" label="GHOST"></gp-button>
          <gp-button variant="primary" disabled label="LOCKED"></gp-button>
        </div>
      </div>
    </div>

    <div class="gym-card">
      <div class="gym-card-meta"><span>&lt;gp-meter&gt;</span><span>HP, Segmented RAM &amp; Vertical Capacity</span></div>
      <div style="display:grid;grid-template-columns:1fr auto;gap:14px;align-items:center">
        <div class="gym-stack">
          <gp-meter id="demoHp" label="VITALITY HP" value="184" max="220" variant="hp"></gp-meter>
          <gp-meter id="demoRam" label="CYBERDECK RAM" value="6" max="8" variant="ram" segments="8"></gp-meter>
          <gp-meter label="STREET CRED XP" value="740" max="1000" variant="xp"></gp-meter>
        </div>
        <gp-meter label="CAP" value="154" max="180" variant="vertical" warn-at="85"></gp-meter>
      </div>
    </div>

    <div class="gym-card">
      <div class="gym-card-meta"><span>&lt;gp-slot&gt;</span><span>5-Tier Rarity, Cooldown &amp; Locked States</span></div>
      <div class="gym-stack">
        <gp-slot name="Kiroshi 'Cockatrice'" slot-label="OPTICS" tier="5" stat="CRIT +28% · CAP 30" selected equipped></gp-slot>
        <gp-slot name="Mantis Blades" slot-label="ARMS" tier="4" stat="DMG +44 · COOLDOWN" cooldown="48"></gp-slot>
        <gp-slot name="Blackwall Shard" slot-label="OS" tier="3" stat="REQUIRES LVL 20" locked></gp-slot>
      </div>
    </div>

    <div class="gym-card">
      <div class="gym-card-meta"><span>&lt;gp-tabs&gt; + &lt;gp-tag&gt;</span><span>Nav Tabs &amp; Sculpted Non-Pill Tags</span></div>
      <gp-tabs active="street" items='[{{"id":"street","label":"District","action":"ability1"}},{{"id":"ripper","label":"Ripperdoc","action":"ability2"}},{{"id":"combat","label":"Combat","action":"ability3"}}]'></gp-tabs>
      <div class="gym-row">
        <gp-tag tone="tier2" label="T2 UNCOMMON"></gp-tag>
        <gp-tag tone="tier3" label="T3 RARE"></gp-tag>
        <gp-tag tone="tier4" label="T4 EPIC"></gp-tag>
        <gp-tag tone="tier5" label="T5 ICONIC"></gp-tag>
        <gp-tag tone="check-ok" label="INT 7/7"></gp-tag>
        <gp-tag tone="check-locked" label="BODY 4/6"></gp-tag>
      </div>
    </div>

    <div class="gym-card">
      <div class="gym-card-meta"><span>&lt;gp-control&gt;</span><span>Game-Native Controls (Zero &lt;select&gt;)</span></div>
      <div class="gym-stack">
        <gp-control type="toggle" label="Kiroshi Chromatic FX" value="on"></gp-control>
        <gp-control type="slider" label="SFX Master Volume" value="80"></gp-control>
        <gp-control type="stepper" label="Difficulty Tier" value="HARD" options="STORY,NORMAL,HARD,VERY HARD"></gp-control>
      </div>
    </div>

    <div class="gym-card">
      <div class="gym-card-meta"><span>&lt;gp-panel&gt; + &lt;gp-toast&gt;</span><span>Framed Container + Pooled Toast</span></div>
      <gp-panel title="SECTOR 09 // BRIEF" subtitle="ACTIVE CONTRACT">
        <p style="font-size:13px;color:var(--gp-ink-muted);margin-bottom:10px">Calm inner well preserves contrast across all 6 token packs. Click below to test pooled toast replacement.</p>
        <gp-button id="toastDemoBtn" variant="secondary" action="interact" label="FIRE POOLED TOAST"></gp-button>
      </gp-panel>
    </div>
  </div>

  <h2 class="gym-sec-title">Tier 2 — Advanced Gameplay Organisms ({len(organisms)})</h2>
  <div class="gym-grid">
    {"".join(org_cards)}
  </div>
</div>

{script_inc}
<script>
  document.querySelectorAll('[data-theme-pick]').forEach((b) => {{
    b.addEventListener('click', () => {{
      const t = b.dataset.themePick;
      document.documentElement.dataset.theme = t;
      document.querySelectorAll('[data-theme-pick]').forEach((x) => x.classList.toggle('active', x === b));
      if (window.GameToast) window.GameToast.show('THEME // ' + t.toUpperCase());
    }});
  }});

  document.querySelectorAll('[data-input-mode]').forEach((b) => {{
    b.addEventListener('click', () => {{
      const m = b.dataset.inputMode;
      window.GameUIKit.setInputMode(m);
      document.querySelectorAll('[data-input-mode]').forEach((x) => x.classList.toggle('active', x === b));
    }});
  }});

  document.querySelectorAll('[data-qa]').forEach((b) => {{
    b.addEventListener('click', () => {{
      const mode = b.dataset.qa;
      const canvas = document.getElementById('gymCanvas');
      canvas.classList.remove('qa-greyscale', 'qa-cvd', 'qa-squint');
      if (mode !== 'none') canvas.classList.add('qa-' + mode);
      document.querySelectorAll('[data-qa]').forEach((x) => x.classList.toggle('active', x === b));
    }});
  }});

  let stressed = false;
  document.getElementById('gymStressBtn').addEventListener('click', (e) => {{
    stressed = !stressed;
    e.currentTarget.classList.toggle('active', stressed);
    document.getElementById('gymCurrency').setAttribute('value', stressed ? '999999' : '1480');
    document.getElementById('demoHp').setAttribute('value', stressed ? '99999' : '184');
    document.getElementById('demoHp').setAttribute('max', stressed ? '99999' : '220');
    document.getElementById('demoPrimaryBtn').setAttribute('label', stressed ? 'INSTALLIEREN CYBERWARE PROTOTYP' : 'INSTALL CHROME');
  }});

  document.getElementById('addCashBtn').addEventListener('gp-click', () => {{
    document.getElementById('gymCurrency').add(350);
  }});
  document.getElementById('toastDemoBtn').addEventListener('gp-click', () => {{
    if (window.GameToast) window.GameToast.show('POOLED TOAST // 0-STACK OVERFLOW');
  }});
  const openModalBtn = document.getElementById('openModalBtn');
  const demoModal = document.getElementById('demoModal');
  if (openModalBtn && demoModal) {{
    openModalBtn.addEventListener('gp-click', () => demoModal.open());
  }}
</script>
</body>
</html>
"""


def init_kit(name: str, theme: str, genre: str, out_dir: str, export_engine: str = None, inline_gym: bool = False) -> dict:
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    tok_src = ROOT_DIR / "templates" / "tokens" / f"{theme}.json"
    tokens = json.loads(tok_src.read_text(encoding="utf-8"))

    # 1. Tokens (DTCG + CSS)
    tok_dst = out / "tokens.dtcg.json"
    shutil.copyfile(tok_src, tok_dst)
    css_dst = out / "tokens.css"
    css_dst.write_text(export_engine_tokens.to_css(tokens), encoding="utf-8")

    # 2. Shared styles + 10 Base Primitives + Genre Organisms
    shutil.copyfile(ROOT_DIR / "templates" / "kit_styles.css", out / "kit.css")
    shutil.copyfile(ROOT_DIR / "templates" / "kit_base.js", out / "base.js")
    org_keys = list(GENRE_ORGANISMS[genre])
    (out / "organisms.js").write_text(extract_organisms_js(org_keys), encoding="utf-8")

    # 3. Living Component Gym
    gym_html = render_gym_html(name, theme, genre, org_keys, inline_assets=inline_gym, out_dir=out)
    gym_dst = out / "component-gym.html"
    gym_dst.write_text(gym_html, encoding="utf-8")

    # 4. Optional native engine token exports
    engine_files = []
    if export_engine:
        eng_dir = out / "engine"
        engine_files = [os.path.relpath(p, out) for p in export_engine_tokens.export_tokens(str(tok_dst), export_engine, str(eng_dir))]

    # 5. Machine-checkable kit.manifest.json
    manifest = {
        "schemaVersion": "1.0.0",
        "gameName": name,
        "theme": theme,
        "genre": genre,
        "tokensFile": "tokens.dtcg.json",
        "cssTokensFile": "tokens.css",
        "primitives": PRIMITIVE_META,
        "organisms": [ORGANISM_META[k] for k in org_keys],
        "gymFile": "component-gym.html",
        "engineExports": engine_files,
    }
    (out / "kit.manifest.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    return manifest


def main():
    ap = argparse.ArgumentParser(description="Scaffold a local Game UI Component Library + Interactive Component Gym.")
    ap.add_argument("--name", required=True, help="Game title (e.g. 'Neon Veil')")
    ap.add_argument("--theme", choices=THEMES, default="cyberpunk-noir")
    ap.add_argument("--genre", choices=list(GENRE_ORGANISMS.keys()), default="universal")
    ap.add_argument("--out", required=True, help="Output directory (e.g. ./ui-kit)")
    ap.add_argument("--export-engine", choices=("css", "godot", "unity", "unreal", "all"), default=None)
    ap.add_argument("--inline-gym", action="store_true", help="Inline CSS/JS into component-gym.html for standalone portability")
    args = ap.parse_args()

    manifest = init_kit(args.name, args.theme, args.genre, args.out, args.export_engine, args.inline_gym)
    print(f"Initialized game-ui-kit '{manifest['gameName']}' ({manifest['theme']} / {manifest['genre']}) -> {args.out}")
    print(f"  - 10 Base Primitives (base.js) + {len(manifest['organisms'])} Organisms (organisms.js)")
    print(f"  - Living Component Gym: {os.path.join(args.out, manifest['gymFile'])}")
    if manifest["engineExports"]:
        print("  - Engine exports:", ", ".join(manifest["engineExports"]))
    return 0


if __name__ == "__main__":
    sys.exit(main())
