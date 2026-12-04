# Atomic Game UI Architecture

Grounded in AAA studio practices (`arXiv:2608.00313v1`), Riot Games' encapsulated *Hextech* Web Component system, Unreal Engine 5 *CommonUI* template styles, Unity 6.7 *UI Toolkit*, and Brad Frost's Atomic Design methodology.

## Why Component-Library-First Beats Screen-by-Screen Authoring
1. **Zero cross-screen drift:** Every button, meter, slot, and modal reads one W3C DTCG token sheet (`tokens.dtcg.json` → `tokens.css`). Changing a theme token re-skins the entire game in one line.
2. **State completeness by construction:** Rest, hover, pressed, focused, selected, disabled, empty, and loading are built and verified once in the **Component Gym** rather than forgotten on Screen #4.
3. **Agent context reuse:** Following Storybook-for-Agents, `kit.manifest.json` + `base.js` + `organisms.js` give AI coding agents an exact, compact API surface so composing a new screen requires assembling verified `<gp-*>` tags instead of authoring hundreds of lines of ad-hoc CSS.
4. **Native engine portability:** W3C DTCG 2025.10 tokens export cleanly to Web CSS, Godot 4 `.tres` Theme resources, Unity UI Toolkit `.uss` stylesheets, and Unreal Engine 5 CommonUI JSON style sets.

## The Four Tiers
- **Tier 0 — Tokens & Materials:** 60-30-10 surfaces, CVD-verified semantic signals, 5-tier loot rarity (`T1–T5`), 3-role typography (`display`, `body`, `mono`), spacing/chamfer geometry, and spring timings.
- **Tier 1 — Base Primitives (10):** Indivisible game atoms (`<gp-button>`, `<gp-panel>`, `<gp-meter>`, `<gp-currency>`, `<gp-slot>`, `<gp-glyph>`, `<gp-tabs>`, `<gp-tag>`, `<gp-control>`, `<gp-toast>`).
- **Tier 2 — Advanced Organisms:** Gameplay-specific modules composed strictly out of Tier 1 primitives (`<gp-stat-inspector>`, `<gp-dialogue-stack>`, `<gp-holocall>`, `<gp-quickhack-scanner>`, `<gp-shop-card>`, `<gp-confirm-modal>`).
- **Tier 3 — Living Component Gym:** Standalone interactive workshop (`component-gym.html`) testing every primitive and organism across themes, stress copy, max digits, CVD filters, and `KB ↔ Xbox ↔ PS ↔ Touch` input devices.
