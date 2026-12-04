# Tier 2 — Advanced Gameplay Organisms

Organisms compose Tier 1 primitives into high-craft, genre-authentic gameplay widgets. Games select only the organisms matching their core loop via `init_kit.py --genre` or `add_component.py --add`.

| Tag | Genre Fit | Composed From | Behavior & UX Rules |
|---|---|---|---|
| `<gp-stat-inspector>` | Universal / RPG / Cyberware | `<gp-panel>`, `<gp-tag>`, `<gp-button>` | Side-by-side Equipped vs. Inspected comparison (`+14% CRIT ▲` / `-4 DEF ▼`), tabular numbers, single primary CTA + optional secondary Tier Upgrade action. |
| `<gp-dialogue-stack>` | Cyberpunk / Narrative RPG | `<gp-tag>`, `<gp-glyph>` | World-first floating dialogue choices: primary accent (`story`) advances plot, cool secondary (`intel`) dims once asked, inline attribute-check chips (`INT 7/7` unlocked vs `BODY 4/6` locked). |
| `<gp-holocall>` | Cyberpunk / Sci-Fi / Tactical | `<gp-panel>` | Scanlined comms frame with animated audio equalizer bars (paused under `prefers-reduced-motion`) and frame-breaking portrait slot (`margin-top: -32px`). |
| `<gp-quickhack-scanner>` | Cyberpunk / Tactical Stealth | `<gp-panel>`, `<gp-meter>`, `<gp-tag>` | Split optical overlay: left RAM-cost + upload-time Quickhack queue, right Target Data Dossier (affiliation, threat, weaknesses, bounty, animated upload progress bar). |
| `<gp-shop-card>` | Auto-Battler / Roguelike / Shop | `<gp-tag>`, `<gp-currency>` | Cost-coded border/header (`1g` Slate → `5g` Legendary Gold), trait tags, and top-breaking `2-STAR READY` pair shimmer banner; dispatches `gp-buy`. |
| `<gp-confirm-modal>` | Universal (Destructive Guard) | `<gp-panel>`, `<gp-button>`, `<gp-glyph>` | Blocking `role="dialog" aria-modal="true"` overlay with `Esc` cancel, initial focus on safe Cancel button, and explicit destructive confirm verb. |
