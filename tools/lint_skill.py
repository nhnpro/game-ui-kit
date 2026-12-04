#!/usr/bin/env python3
"""Integrity, frontmatter, token schema, and AST security linter for game-ui-kit."""
import ast
import glob
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def main():
    errs = []

    # 1. SKILL.md frontmatter + length check
    skill_md = os.path.join(ROOT, "SKILL.md")
    lines = open(skill_md, encoding="utf-8").read().splitlines()
    if len(lines) > 220:
        errs.append(f"SKILL.md too long: {len(lines)} lines (>220)")
    if not lines or lines[0] != "---" or "---" not in lines[1:]:
        errs.append("SKILL.md missing YAML frontmatter")
    else:
        fm = "\n".join(lines[1:lines.index("---", 1)])
        if "name: game-ui-kit" not in fm:
            errs.append("SKILL.md frontmatter must declare 'name: game-ui-kit'")
        if "description:" not in fm:
            errs.append("SKILL.md frontmatter missing description")

    # 2. Token pack JSON validation
    req_colors = {"bg", "surface", "panel", "well", "border", "borderMuted", "ink", "inkMuted", "primary", "primaryInk", "info", "danger", "tier1", "tier2", "tier3", "tier4", "tier5"}
    for p in sorted(glob.glob(os.path.join(ROOT, "templates", "tokens", "*.json"))):
        data = json.load(open(p, encoding="utf-8"))
        missing = req_colors - set(data.get("color", {}).keys())
        if missing:
            errs.append(f"{os.path.relpath(p, ROOT)} missing colors: {sorted(missing)}")

    # 3. AST security scan on scripts/ and tools/
    banned_calls = {"eval", "exec", "compile", "__import__"}
    banned_net = {"urllib", "http", "requests", "httpx", "aiohttp", "socket"}
    for folder in ("scripts", "tools"):
        for p in sorted(glob.glob(os.path.join(ROOT, folder, "*.py"))):
            tree = ast.parse(open(p, encoding="utf-8").read(), filename=p)
            for node in ast.walk(tree):
                if isinstance(node, ast.Call):
                    if isinstance(node.func, ast.Name) and node.func.id in banned_calls:
                        errs.append(f"{p}:{node.lineno}: banned call {node.func.id}()")
                    if isinstance(node.func, ast.Attribute) and node.func.attr in ("system", "popen"):
                        errs.append(f"{p}:{node.lineno}: banned shell call .{node.func.attr}()")
                    for kw in node.keywords:
                        if kw.arg == "shell" and isinstance(kw.value, ast.Constant) and kw.value.value is True:
                            errs.append(f"{p}:{node.lineno}: shell=True forbidden")
                elif folder == "scripts" and isinstance(node, ast.Import):
                    for a in node.names:
                        if a.name.split(".")[0] in banned_net:
                            errs.append(f"{p}:{node.lineno}: network import {a.name} forbidden in scripts/")

    if errs:
        print("\n".join(errs))
        return 1
    print("OK")
    return 0


if __name__ == "__main__":
    sys.exit(main())
