"""Inventory Remotion-related versions. Read JSON only, without invoking node or package scripts."""
import argparse
import json
from pathlib import Path
import re

PACKAGE = re.compile(r"(?:remotion|@remotion/[a-z0-9._-]+)")


def data(path):
    if not path.is_file():
        return {}
    return json.loads(path.read_text(encoding="utf-8"))


def inventory(root):
    if not (root / "package.json").is_file():
        raise ValueError("Choose the directory containing package.json")
    pkg = data(root / "package.json")
    req = {}
    for key in ("dependencies", "devDependencies", "peerDependencies", "optionalDependencies"):
        req.update({name: v for name, v in pkg.get(key, {}).items() if PACKAGE.fullmatch(name)})
    lock = data(root / "package-lock.json")
    rows = {}
    warnings = []
    for name, requested in sorted(req.items()):
        resolved = lock.get("packages", {}).get("node_modules/" + name, {}).get("version")
        if not resolved:
            resolved = lock.get("dependencies", {}).get(name, {}).get("version")
        installed = data(root / "node_modules" / name / "package.json").get("version")
        if installed and resolved and installed != resolved:
            warnings.append(f"{name} differs between the local installation and lockfile")
        rows[name] = {"requested": requested, "npm_lock": resolved, "installed_here": installed}
    for column in ("npm_lock", "installed_here"):
        found = {r[column] for r in rows.values() if r[column]}
        if len(found) > 1:
            warnings.append(f"Mixed {column} versions. Check package alignment.")
    if any(not r["installed_here"] for r in rows.values()):
        warnings.append("Some packages are absent locally or hoisted. Verify the workspace resolver.")
    return {"packageManager": pkg.get("packageManager"), "direct": rows, "warnings": warnings,
            "scope": "Direct dependencies and local npm records. Inspect other lockfiles and workspace roots separately."}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("project", type=Path)
    try:
        print(json.dumps(inventory(parser.parse_args().project), indent=2))
    except (ValueError, OSError, AttributeError, TypeError) as exc:
        parser.error(str(exc))
