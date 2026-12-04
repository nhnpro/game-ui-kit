# game-ui-kit

**Component-Library-First Game UI Skill & Zero-Dependency Web Component Kit** — *"shadcn/ui + Riot Hextech Web Components + Storybook-for-Agents for Video Games."*

Companion to [`nhnpro/game-polish`](https://github.com/nhnpro/game-polish): build and verify a game's reusable UI primitives, genre organisms, and cross-engine design tokens **first**, then assemble full screens with zero visual drift.

> **[Open the Live Interactive Component Gym → `https://nhnpro.github.io/game-ui-kit/`](https://nhnpro.github.io/game-ui-kit/)**
> Switch live across all **6 theme packs**, **KB ↔ Xbox ↔ PS ↔ Touch** input glyphs, **`+50%` stress copy**, **`999,999` max digits**, and **CVD filters**.

---

## Multi-Theme Preview (Zero Component Code Changes)

Every component reads `--gp-*` custom properties generated from W3C DTCG 2025.10 token packs—zero hardcoded theme colors inside component CSS or JS.

| Cyberpunk Noir + Keyboard Glyphs | Hextech Brass + Xbox Controller Glyphs |
| :---: | :---: |
| ![Cyberpunk Noir Component Gym](docs/images/gym-cyberpunk.jpg) | ![Hextech Brass Component Gym](docs/images/gym-hextech.jpg) |

---

## 4-Tier Architecture

| Tier | Output | Responsibility |
| --- | --- | --- |
| **0. Design Tokens** | `tokens.dtcg.json` + `tokens.css` | W3C DTCG 2025.10 tokens (60-30-10 surfaces, CVD-safe semantics, 5-tier rarity, 3-role type, spring timings) |
| **1. Base Primitives (10)** | `ui-kit/base.js` | Zero-dependency `<gp-*>` Custom Elements with full interactive states & live `<gp-glyph>` swapping |
| **2. Genre Organisms (6)** | `ui-kit/organisms.js` | Gameplay modules composed strictly from Tier 1 primitives (`stat-inspector`, `dialogue-stack`, `holocall`, `quickhack-scanner`, `shop-card`, `confirm-modal`) |
| **3. Living Component Gym** | `ui-kit/component-gym.html` | Isolated QA workshop: State Matrix, `+50%` text stress, `999,999` tabular digits, CVD simulation, and automated Playwright gating |

---

## Quickstart

### 1. Scaffold a Local Component Library (shadcn-style Ownership)

```bash
python3 scripts/init_kit.py \
  --name "Neon Veil" \
  --theme cyberpunk-noir \
  --genre cyberpunk-rpg \
  --out ./ui-kit \
  --export-engine all
```

**Available Themes (`templates/tokens/`):**
`cyberpunk-noir` · `hextech-brass` · `dark-fantasy` · `underworld-occult` · `sci-fi-glass` · `arcade-chunky`

**Available Genre Presets:**
`cyberpunk-rpg` · `auto-battler` · `action-rpg` · `roguelike` · `card-battler` · `shooter` · `universal`

### 2. Add Extra Genre Organisms On Demand

```bash
python3 scripts/add_component.py --kit ./ui-kit --add shop-card
```

### 3. Verify the Living Component Gym in Playwright

Runs desktop (`1440×810`) + mobile (`390×844`) audits checking `0` console errors, `0` horizontal overflow, `+50%` stress resilience, `>= 44 px` touch targets, `100%` Custom Element registration, and live `KB → Xbox → PS → Touch` glyph reactivity:

```bash
python3 scripts/check_gym.py ./ui-kit/component-gym.html --shots ./ui-kit/qa_shots
```

### 4. Export Tokens to Native Game Engines

```bash
python3 scripts/export_engine_tokens.py ./ui-kit/tokens.dtcg.json --target all --out ./ui-kit/engine
```

| Target | Generated File | Engine Integration |
| --- | --- | --- |
| **Web / HTML5** | `tokens.css` | CSS Custom Properties (`:root`) for `<gp-*>` Web Components |
| **Godot 4** | `godot_theme.tres` | Native Godot 4 `Theme` resource with `StyleBoxFlat` & color tokens |
| **Unity UI Toolkit** | `unity_tokens.uss` | USS `:root` custom properties for Unity 6 UI Toolkit |
| **Unreal Engine 5** | `ue5_commonui_style.json` | UE5 CommonUI style data-table payload |

---

## Component Catalog

### Tier 1 — 10 Base Primitives

| Tag | Role | Key Built-In Behaviors |
| --- | --- | --- |
| `<gp-button>` | Primary / Secondary / Danger / Ghost CTA | `<= 440 px` cap, spring press, `busy-ms` double-press guard, embedded `<gp-glyph>` |
| `<gp-panel>` | Game-framed chassis | `default` / `accent` / `danger` framing, corner brackets, calm inner well |
| `<gp-meter>` | HP, XP, RAM pips & Capacity gauge | Continuous, segmented pips (`segments="8"`), vertical pillar + overclock zone, `tabular-nums` |
| `<gp-currency>` | Kinetic currency counter | Reserved `7ch` width (`999,999` safe), roll-up ticker, floating `+Delta` burst via `el.add(n)` |
| `<gp-slot>` | Inventory / Cyberware / Skill slot | 5-tier rarity edge, cooldown sweep overlay, `selected` / `equipped` / `locked` states |
| `<gp-glyph>` | Reactive input icon | Global live switch across `kb`, `xbox`, `ps`, and `touch` (`window.GameInputMode.set(...)`) |
| `<gp-tabs>` | Horizontal / Vertical tab bar | Keyboard-navigable with zero layout shift & active glyph inversion |
| `<gp-tag>` | Rarity & Attribute-Check chips | Non-pill sculpted chamfer tags (`tier1`–`tier5`, `check-ok`, `check-locked`) |
| `<gp-control>` | Game-native settings input | `stepper`, `slider`, and `toggle` — zero native browser `<select>` dropdowns |
| `<gp-toast>` | Pooled notification banner | Auto-clearing `window.GameToast.show(msg, tone)` with spring reveal |

### Tier 2 — 6 Advanced Gameplay Organisms

| Tag | Best For | Composition |
| --- | --- | --- |
| `<gp-stat-inspector>` | RPGs, Ripperdocs, Loadouts | Side-by-side stat deltas (`+10`, `-12`) + tier tag + single confirm CTA |
| `<gp-dialogue-stack>` | Narrative RPGs, Visual Novels | World-first subtitle bar + Story (primary) vs. Intel (dims once asked) + locked attribute checks |
| `<gp-holocall>` | Cyberpunk, Sci-Fi, Tactical Ops | Scanlined live comms frame + animated 4-bar equalizer + bust portrait slot |
| `<gp-quickhack-scanner>` | Netrunning, Tactical Scans | Quickhack RAM/upload queue paired with Target Dossier & live upload `<gp-meter>` |
| `<gp-shop-card>` | Auto-Battlers, Roguelikes, Deckbuilders | Cost-tier frame, trait tags, top-breaking `2-STAR READY` pair shimmer |
| `<gp-confirm-modal>` | Destructive Actions (Dismantle / Spend) | Focus-trapped modal with `Esc` dismiss, safe default focus on Cancel, danger confirm |

---

## Pairing with `game-polish`

Use the two companion skills together for AAA-grade UI workflows:

1. **`game-ui-kit` (Build & Verify the System):** Define tokens → scaffold `ui-kit/` → verify every primitive and organism inside the Living Component Gym (`scripts/check_gym.py`).
2. **`game-polish` (Compose & Art-Direct Full Screens):** Assemble Lobby, HUD, Shop, and Loadout screens strictly from `<gp-*>` components, add painted key art and responsive safe-area framing, and run full-screen perceptual QA.

---

## Running Tests & Skill Linter

```bash
python3 tools/lint_skill.py
python3 -m unittest discover -s tools -p 'test_*.py' -v
```

## License

MIT — see [LICENSE](LICENSE).
