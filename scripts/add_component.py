#!/usr/bin/env python3
"""shadcn-style component adder for an existing game-ui-kit directory.

Usage:
  python3 scripts/add_component.py --kit ./ui-kit --add quickhack-scanner
"""
import argparse
import json
import sys
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

import init_kit  # noqa: E402


def add_organism(kit_dir: str, comp_key: str) -> dict:
    kd = Path(kit_dir)
    mf_path = kd / "kit.manifest.json"
    if not mf_path.exists():
        raise FileNotFoundError(f"No kit.manifest.json found in {kd}")
    manifest = json.loads(mf_path.read_text(encoding="utf-8"))

    existing_keys = []
    tag_to_key = {v["tag"]: k for k, v in init_kit.ORGANISM_META.items()}
    for org in manifest.get("organisms", []):
        k = tag_to_key.get(org["tag"])
        if k:
            existing_keys.append(k)

    if comp_key not in existing_keys:
        existing_keys.append(comp_key)
        manifest["organisms"].append(init_kit.ORGANISM_META[comp_key])

    (kd / "organisms.js").write_text(init_kit.extract_organisms_js(existing_keys), encoding="utf-8")
    gym_html = init_kit.render_gym_html(manifest["gameName"], manifest["theme"], manifest["genre"], existing_keys)
    (kd / "component-gym.html").write_text(gym_html, encoding="utf-8")
    mf_path.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    return manifest


def main():
    ap = argparse.ArgumentParser(description="Add an Advanced Gameplay Organism to an existing game-ui-kit directory.")
    ap.add_argument("--kit", required=True, help="Path to existing ui-kit directory")
    ap.add_argument("--add", required=True, choices=list(init_kit.ORGANISM_META.keys()), help="Organism key to add")
    args = ap.parse_args()
    mf = add_organism(args.kit, args.add)
    print(f"Added '{args.add}' to {args.kit} (total organisms: {len(mf['organisms'])})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
