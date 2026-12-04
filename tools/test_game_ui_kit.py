#!/usr/bin/env python3
"""Unit and Playwright verification suite for game-ui-kit."""
import json
import os
import subprocess
import sys
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
INIT_KIT = os.path.join(ROOT, "scripts", "init_kit.py")
ADD_COMP = os.path.join(ROOT, "scripts", "add_component.py")
CHECK_GYM = os.path.join(ROOT, "scripts", "check_gym.py")
LINT = os.path.join(ROOT, "tools", "lint_skill.py")


class GameUIKitTest(unittest.TestCase):
    def test_lint_passes(self):
        r = subprocess.run([sys.executable, LINT], capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)

    def test_init_add_export_and_gym_playwright(self):
        with tempfile.TemporaryDirectory() as d:
            kit_dir = os.path.join(d, "ui-kit")
            r = subprocess.run(
                [
                    sys.executable, INIT_KIT,
                    "--name", "Neon Veil",
                    "--theme", "cyberpunk-noir",
                    "--genre", "cyberpunk-rpg",
                    "--out", kit_dir,
                    "--export-engine", "all",
                ],
                capture_output=True, text=True,
            )
            self.assertEqual(r.returncode, 0, r.stdout + r.stderr)

            with open(os.path.join(kit_dir, "kit.manifest.json"), encoding="utf-8") as fh:
                mf = json.load(fh)
            self.assertEqual(len(mf["primitives"]), 10)
            self.assertEqual(len(mf["organisms"]), 5)
            for eng in ("engine/tokens.css", "engine/godot_theme.tres", "engine/unity_tokens.uss", "engine/ue5_commonui_style.json"):
                self.assertTrue(os.path.exists(os.path.join(kit_dir, eng)), f"missing {eng}")

            # Add 6th organism via shadcn-style CLI
            ra = subprocess.run([sys.executable, ADD_COMP, "--kit", kit_dir, "--add", "shop-card"], capture_output=True, text=True)
            self.assertEqual(ra.returncode, 0, ra.stdout + ra.stderr)
            with open(os.path.join(kit_dir, "kit.manifest.json"), encoding="utf-8") as fh:
                mf2 = json.load(fh)
            self.assertEqual(len(mf2["organisms"]), 6)

            # Verify Living Component Gym in Playwright across Desktop + Mobile + Stress + Input Swap
            rg = subprocess.run([sys.executable, CHECK_GYM, os.path.join(kit_dir, "component-gym.html"), "--json"], capture_output=True, text=True)
            self.assertEqual(rg.returncode, 0, rg.stdout + rg.stderr)
            report = json.loads(rg.stdout)
            self.assertTrue(report["passed"])
            for vp in report["viewports"]:
                self.assertFalse(vp["overflowX"])
                self.assertFalse(vp["stressOverflowX"])
                self.assertTrue(vp["inputGlyphReactive"])
                self.assertEqual(vp["unregistered"], [])
                self.assertEqual(vp["errors"], [])


if __name__ == "__main__":
    unittest.main()
