---
name: game-ui-kit
description: Component-Library-First Game UI skill (companion to game-polish). Designs, generates, themes, and verifies a game's reusable Base Primitives (<gp-button>, <gp-meter>, <gp-slot>, <gp-glyph>, etc.), Genre Advanced Organisms (<gp-stat-inspector>, <gp-dialogue-stack>, <gp-holocall>, <gp-quickhack-scanner>, <gp-shop-card>, <gp-confirm-modal>), Interactive Component Gym (Storybook for Games), and W3C DTCG 2025.10 token exports to Godot 4, Unity UI Toolkit, and UE5 CommonUI. Use when building a reusable component library for a game before assembling full screens.
license: MIT
metadata:
  author: nhnpro
  version: "1.0.0"
---

# game-ui-kit

Build a game's **verified Component Library first**—then assemble every game
screen from those primitives with zero visual drift. Companion to
`game-polish` (multi-screen IA, screen budgets, painted art & perceptual QA).

| Tier | Artifact | Responsibility |
|---|---|---|
| **0. Tokens** | `tokens.dtcg.json` + `tokens.css` | 60-30-10 surfaces, CVD-safe semantics, 5-tier rarity, 3-role type, spring timings |
| **1. Base Primitives (10)** | `ui-kit/base.js` | Zero-dependency `<gp-*>` Web Components with full state & input-glyph coverage |
| **2. Advanced Organisms** | `ui-kit/organisms.js` | Genre-selected gameplay modules composed strictly from Tier 1 primitives |
| **3. Living Component Gym** | `ui-kit/component-gym.html` | Isolated Storybook workshop: State Matrix, `+50%` Stress, `999,999`, CVD, `KB↔Gamepad↔Touch` |

## Workflow

### 1. Initialize the Game's Local Component Library
Scaffold a self-contained `ui-kit/` directly inside the game project (shadcn-style local ownership—zero external runtime lock-in):

```bash
python3 scripts/init_kit.py \
  --name "<Game Name>" \
  --theme <cyberpunk-noir|hextech-brass|dark-fantasy|underworld-occult|sci-fi-glass|arcade-chunky> \
  --genre <cyberpunk-rpg|auto-battler|action-rpg|roguelike|card-battler|shooter|universal> \
  --out ./ui-kit \
  [--export-engine godot|unity|unreal|all]
```

This generates:
- `kit.manifest.json` (validated against `schemas/kit_manifest.schema.json`)
- `tokens.dtcg.json` + `tokens.css` (W3C DTCG 2025.10 tokens + CSS custom properties)
- `base.js` (all 10 Base Primitives registered as Custom Elements)
- `organisms.js` (universal + genre-matched Advanced Organisms)
- `component-gym.html` (interactive Component Gym for live visual & automated QA)

### 2. Add or Customize Genre Components On Demand
Add extra organisms into an existing `ui-kit/` without regenerating tokens:

```bash
python3 scripts/add_component.py --kit ./ui-kit --add <stat-inspector|dialogue-stack|holocall|quickhack-scanner|shop-card|confirm-modal>
```

### 3. Verify the Component Gym Before Building Any Full Screen
Run the automated Playwright Component Gym gate across desktop (`1440×810`), narrow mobile (`390×844`), `+50%` stress copy, `999,999` max digits, and `KB ↔ Xbox ↔ PS ↔ Touch` input swaps:

```bash
python3 scripts/check_gym.py ./ui-kit/component-gym.html --shots ./ui-kit/qa_shots
```

Require `0` console/page errors, `0` horizontal overflow, `0` clipped text, `>= 44 px` touch hit height on primary controls, visible `:focus-visible` rings, tabular numerals on every meter/counter, and visually inspected gym screenshots before composing screens.

### 4. Export Tokens to Native Game Engines (Optional)
Convert `tokens.dtcg.json` to native engine theme assets at any time:

```bash
python3 scripts/export_engine_tokens.py ./ui-kit/tokens.dtcg.json --target <css|godot|unity|unreal|all> --out ./ui-kit/engine
```

### 5. Compose Screens Strictly From the Verified Kit
When assembling full screens (`Lobby`, `HUD`, `Ripperdoc`, `Shop`, `Combat`), import `./ui-kit/tokens.css`, `./ui-kit/base.js`, and `./ui-kit/organisms.js`—never re-author ad-hoc buttons, meters, slots, or modals inline. Hand off composed screens to `game-polish` Stage B for painted-world framing and full-screen perceptual QA.

## Component Catalog

### Tier 1 — 10 Base Primitives (`references/base-primitives.md`)
- `<gp-button>` — Primary / Secondary / Danger / Ghost CTA with spring depress, `<= 440 px` cap, double-press guard (`busy-ms`) and live `<gp-glyph>` keycap
- `<gp-panel>` — Game-framed chassis (`default` / `accent` / `danger`) with corner brackets and calm inner well
- `<gp-meter>` — Slanted HP, XP, segmented RAM/Ammo pips, and vertical Capacity + overclock zone pillar with tabular digits
- `<gp-currency>` — Fixed-width kinetic roll-up counter with floating `+Delta` burst (`el.add(amount)`)
- `<gp-slot>` — Art-first inventory/cyberware/skill slot with 5-tier rarity frame, cooldown sweep, stack count, `selected` / `equipped` / `locked`
- `<gp-glyph>` — Reactive input icon switching live across `kb`, `xbox`, `ps`, and `touch`
- `<gp-tabs>` — Keyboard-navigable horizontal/vertical tab bar with zero layout shift
- `<gp-tag>` — Sculpted non-pill tier rarity (`tier1`–`tier5`) and inline attribute-check chips (`check-ok` / `check-locked`)
- `<gp-control>` — Game-native `stepper`, `slider`, and `toggle` (zero native `<select>` dropdowns)
- `<gp-toast>` — Pooled, auto-clearing notification banner (`GameToast.show(msg, tone)`)

### Tier 2 — Advanced Gameplay Organisms (`references/advanced-organisms.md`)
- `<gp-stat-inspector>` — Equipped vs. Inspected side-by-side stat-delta comparison + single primary install/equip CTA
- `<gp-dialogue-stack>` — World-first branching dialogue (primary story vs. optional intel dimming once asked + inline attribute checks)
- `<gp-holocall>` — Scanlined comms portrait frame with animated audio equalizer bars and frame-breaking bust slot
- `<gp-quickhack-scanner>` — Optical scanner pairing RAM/upload-time Quickhack queue with Target Data Dossier + upload progress bar
- `<gp-shop-card>` — Cost-coded shop/champion card with trait tags and top-breaking `2-STAR READY` pair shimmer
- `<gp-confirm-modal>` — Blocking confirm dialog with focus trap, `Esc` dismiss, and destructive-action guard

## Non-Negotiable Library Rules

1. **Tokens own all style.** No hardcoded hex colours inside component Shadow/light styles—every fill, edge, radius, font and spring reads `--gp-*` custom properties.
2. **Every primitive ships all states.** Rest, hover, pressed, focused, selected, disabled (with legible reason), empty and loading must work in isolation inside the Gym.
3. **Zero web-app anatomy.** Never emit native `<select>`, kebab menus, pill-badge spam, chopped `clip-path` + `border` buttons, or robotic `Active`/`Inactive` text labels.
4. **Numbers never jitter.** Every `<gp-meter>`, `<gp-currency>`, `<gp-slot>` count and `<gp-stat-inspector>` delta uses `tabular-nums` with reserved width for `999,999`.
5. **Input-agnostic by default.** Every actionable prompt pairs with `<gp-glyph>` so switching `KB ↔ Xbox ↔ PS ↔ Touch` updates the entire game instantaneously.
6. **Verify in isolation before composing screens.** Pass `scripts/check_gym.py` + visual screenshot inspection before assembling full screens.
