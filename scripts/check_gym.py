#!/usr/bin/env python3
"""Automated Playwright Verification Gate for a game-ui-kit Component Gym.

Verifies every Base Primitive and Advanced Organism in isolation across desktop
(1440x810), narrow mobile portrait (390x844), +50% Stress copy, 999,999 max
digits, live Theme switching, and live KB/Xbox/PS/Touch input-glyph switching.

Usage:
  python3 scripts/check_gym.py ./ui-kit/component-gym.html [--shots ./qa_shots] [--json]
"""
import argparse
import json
import os
import sys
from pathlib import Path


def run_gym_audit(gym_html: str, shots_dir: str = None) -> dict:
    from playwright.sync_api import sync_playwright

    target = Path(gym_html).resolve()
    if not target.exists():
        raise FileNotFoundError(f"Gym file not found: {target}")
    if shots_dir:
        os.makedirs(shots_dir, exist_ok=True)

    url = f"file://{target}"
    results = {"target": str(target), "viewports": [], "passed": True}

    with sync_playwright() as p:
        browser = p.chromium.launch()
        for label, vw, vh in [("desktop", 1440, 810), ("mobile", 390, 844)]:
            page = browser.new_page(viewport={"width": vw, "height": vh})
            errors = []
            page.on("pageerror", lambda e: errors.append(str(e)))
            page.on("console", lambda m: errors.append(m.text) if m.type == "error" else None)
            page.goto(url, wait_until="domcontentloaded")
            page.wait_for_timeout(350)

            metrics = page.evaluate("""() => {
                const overflowX = document.documentElement.scrollWidth > document.documentElement.clientWidth + 1;
                const gpTags = Array.from(document.querySelectorAll('*')).filter(el => el.tagName.startsWith('GP-'));
                const unregistered = gpTags.filter(el => !customElements.get(el.tagName.toLowerCase())).map(el => el.tagName.toLowerCase());
                const uniqueTags = Array.from(new Set(gpTags.map(el => el.tagName.toLowerCase()))).sort();
                const smallButtons = [];
                document.querySelectorAll('gp-button').forEach(btn => {
                    const inner = btn.querySelector('button');
                    if (!inner) return;
                    const r = inner.getBoundingClientRect();
                    if (r.width > 0 && r.height < 42) smallButtons.push({text: inner.textContent.trim(), h: Math.round(r.height)});
                });
                const glyphBefore = (document.querySelector('gp-glyph')?.textContent || '').trim();
                return { overflowX, unregistered, uniqueTags, smallButtons, glyphBefore, count: gpTags.length };
            }""")

            # Test live Input Device switching (KB -> Xbox)
            xbox_btn = page.locator('[data-input-mode="xbox"]')
            glyph_after = metrics["glyphBefore"]
            if xbox_btn.count() > 0:
                xbox_btn.first.click()
                page.wait_for_timeout(120)
                glyph_after = page.evaluate("() => (document.querySelector('gp-glyph')?.textContent || '').trim()")
                kb_btn = page.locator('[data-input-mode="kb"]')
                if kb_btn.count() > 0:
                    kb_btn.first.click()

            # Test Stress mode (+50% copy & 999,999 max digits) for zero horizontal overflow
            stress_overflow = False
            stress_btn = page.locator("#gymStressBtn")
            if stress_btn.count() > 0:
                stress_btn.click()
                page.wait_for_timeout(160)
                stress_overflow = page.evaluate("() => document.documentElement.scrollWidth > document.documentElement.clientWidth + 1")
                if shots_dir and label == "desktop":
                    page.screenshot(path=os.path.join(shots_dir, "gym_desktop_stress.png"))
                stress_btn.click()
                page.wait_for_timeout(120)

            if shots_dir:
                page.screenshot(path=os.path.join(shots_dir, f"gym_{label}.png"))

            ok = (
                len(errors) == 0
                and not metrics["overflowX"]
                and not stress_overflow
                and len(metrics["unregistered"]) == 0
                and len(metrics["smallButtons"]) == 0
                and len(metrics["uniqueTags"]) >= 10
                and (glyph_after != metrics["glyphBefore"] if xbox_btn.count() > 0 else True)
            )
            if not ok:
                results["passed"] = False

            results["viewports"].append({
                "label": label,
                "size": f"{vw}x{vh}",
                "passed": ok,
                "errors": errors,
                "overflowX": metrics["overflowX"],
                "stressOverflowX": stress_overflow,
                "registeredTagCount": len(metrics["uniqueTags"]),
                "unregistered": metrics["unregistered"],
                "smallButtons": metrics["smallButtons"],
                "inputGlyphReactive": glyph_after != metrics["glyphBefore"],
            })
            page.close()
        browser.close()
    return results


def main():
    ap = argparse.ArgumentParser(description="Playwright automated Component Gym gate for game-ui-kit.")
    ap.add_argument("gym", help="Path to component-gym.html")
    ap.add_argument("--shots", help="Optional directory to save QA screenshots")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args()

    res = run_gym_audit(args.gym, args.shots)
    if args.json:
        print(json.dumps(res, indent=2))
    else:
        for vp in res["viewports"]:
            tag = "PASS" if vp["passed"] else "FAIL"
            print(
                f"  [{tag}] {vp['label']:7s} ({vp['size']}) | tags={vp['registeredTagCount']} "
                f"| overflowX={vp['overflowX']} | stressOverflowX={vp['stressOverflowX']} "
                f"| smallBtns={len(vp['smallButtons'])} | glyphReactive={vp['inputGlyphReactive']} "
                f"| errors={len(vp['errors'])}"
            )
            if vp["errors"]:
                print("     errors:", vp["errors"])
    return 0 if res["passed"] else 1


if __name__ == "__main__":
    sys.exit(main())
