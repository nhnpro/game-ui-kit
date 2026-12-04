# Tier 1 — Base Game UI Primitives (10)

Every generated `ui-kit/base.js` registers these 10 zero-dependency Custom Elements. All visuals read `--gp-*` CSS custom properties with zero hardcoded theme hex codes.

| Tag | Attributes / Properties | Key Craft Guarantees |
|---|---|---|
| `<gp-button>` | `variant="primary\|secondary\|danger\|ghost"`, `action="..."`, `busy-ms="350"`, `disabled` | `>= 44 px` touch height, `<= 440 px` max width, spring depress, automatic double-press lock (`busy-ms`), integrated `<gp-glyph>`, zero chopped `clip-path` + `border`. |
| `<gp-panel>` | `title`, `subtitle`, `tone="default\|accent\|danger"` | Sculpted corner brackets, calm inner well (`60%` surface rest), crisp header divider. |
| `<gp-meter>` | `label`, `value`, `max`, `variant="hp\|ram\|xp\|capacity\|vertical"`, `segments`, `warn-at` | Tabular numerals (`font-variant-numeric: tabular-nums`), segmented Cyberdeck/Ammo cell mode, vertical Cyberpunk 2.0 Capacity pillar with dashed overclock warning zone. |
| `<gp-currency>` | `label`, `symbol`, `value`, `tone="primary\|info"` + `.add(delta)` | Fixed-width slot preventing layout jitter up to `999,999`, animated kinetic roll-up + floating `+Delta` pop. |
| `<gp-slot>` | `name`, `slot-label`, `tier="1..5"`, `stat`, `count`, `cooldown="0..100"`, `selected`, `equipped`, `locked`, `icon` | Art-first presentation, 5-tier rarity edge/tint, radial/linear cooldown overlay, visual state illumination (never `Active`/`Inactive` text spam). |
| `<gp-glyph>` | `action="confirm\|cancel\|interact\|scan\|ability1\|ability2\|ability3\|ability4"` | Listens to `gp-input-change` on `document`; swaps live between `KB`, `Xbox`, `PS`, and `Touch` prompts. |
| `<gp-tabs>` | `items='[{"id":"...","label":"...","action":"..."}]'`, `active`, `orientation="horizontal\|vertical"` | Arrow-key + click navigation, active highlight, `0 px` layout shift on tab switch, dispatches `gp-tab-change`. |
| `<gp-tag>` | `tone="tier1..tier5\|check-ok\|check-locked\|story\|intel\|danger"` | Sculpted non-pill tactical chip (`border-radius <= 2 px`), `>= 4.5:1` contrast even in locked/disabled states. |
| `<gp-control>` | `type="stepper\|slider\|toggle"`, `label`, `value`, `min`, `max`, `step`, `options` | Game-native controls replacing forbidden browser `<select>` dropdowns; keyboard + pointer accessible. |
| `<gp-toast>` | Global `window.GameToast.show(message, tone)` | Pooled notification strip (`max 1` visible, replaces cleanly on transitions, `role="status"`). |
