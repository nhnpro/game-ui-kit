# Tier 3 — Living Component Gym & Verification Protocol

Inspired by Storybook-for-Agents and Riot's internal Component Dev Site, every generated `ui-kit/` includes a zero-build, standalone `component-gym.html` plus an automated Playwright verifier (`scripts/check_gym.py`).

## Interactive Gym QA Switches
1. **Theme Switcher:** Swap live across all 6 token packs (`cyberpunk-noir`, `hextech-brass`, `dark-fantasy`, `underworld-occult`, `sci-fi-glass`, `arcade-chunky`) to prove zero hardcoded styles leaked into components.
2. **Input Device Switcher:** Toggle `KB/Mouse` · `Xbox` · `PlayStation` · `Touch` — every `<gp-glyph>` across Base Primitives and Organisms updates live in `< 16 ms`.
3. **Stress & Localization Switch:** Toggle `+50% Long Copy` and `999,999 Max Digits` to expose clipping, wrapping, or tabular jitter before screen composition.
4. **Perceptual & A11y Filters:** Toggle `Normal` · `Greyscale` · `Deuteranopia` · `8px Squint` · `Reduced Motion`.

## Automated Gym Gate (`scripts/check_gym.py`)
Runs Playwright across `1440×810` (Desktop) and `390×844` (Mobile Portrait) in both **Normal** and **Stress** modes and verifies:
- `0` uncaught JS / console errors
- `0` horizontal viewport overflow (`scrollWidth <= clientWidth`)
- `0` unregistered `<gp-*>` custom elements (every tag upgraded cleanly)
- `>= 44 px` height on every primary interactive button/control
- Live input-device switch updates `<gp-glyph>` text across the DOM
- Live theme switch updates `--gp-primary` token without errors
- Captures contact-sheet screenshots for direct human/agent visual inspection
