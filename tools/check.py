"""Check the complete local skill and its resources without starting an editor."""
import argparse
from collections import Counter
from pathlib import Path
import re
from urllib.parse import urlsplit, unquote

DEFAULT = Path(__file__).resolve().parents[1] / "skills" / "video-library"


def require(ok, message):
    if not ok:
        raise ValueError(message)


def check(root):
    require(not root.is_symlink(), "Choose the actual skill directory")
    root = root.resolve(strict=True)
    files = set()
    for p in root.rglob("*"):
        require(not p.is_symlink(), f"Unexpected symlink {p}")
        if p.is_dir():
            continue
        require(p.is_file() and p.suffix in {".md", ".py", ".html", ".tsx", ".yaml"}
                and not p.stat().st_mode & 0o111, f"Unexpected file or executable {p}")
        files.add(p)
    entry = root / "SKILL.md"
    config = root / "agents/openai.yaml"
    catalog = root / "catalog.md"
    require([p for p in files if p.name.lower() == "skill.md"] == [entry], "Expected one entry point")
    require(entry.read_text(encoding="utf-8").startswith("---\nname: video-library\ndescription: "),
            "Invalid skill metadata")
    require("$video-library" in config.read_text(encoding="utf-8"), "Missing $video-library prompt")
    require(catalog in files, "Missing guide catalog")
    linked, listed = set(), Counter()
    for p in files:
        body = p.read_text(encoding="utf-8")
        if p.suffix == ".py":
            compile(body, str(p), "exec")
        if p.suffix in {".html", ".tsx"}:
            require(not re.search(r"""(?:\b(?:src|href)\s*=\s*['"]|url\(['"]?)(?:https?:)?//|"""
                                  r"\b(?:fetch|eval|XMLHttpRequest|WebSocket)\s*\(", body, re.I),
                    f"Review external dependencies in {p}")
        if p.suffix != ".md":
            continue
        for raw in re.findall(r"\]\(([^)\s]+)\)", body):
            url = urlsplit(raw)
            if url.scheme == "https" and url.netloc:
                continue
            target = (p.parent / unquote(url.path)).resolve()
            require(not url.scheme and not url.netloc and not Path(unquote(url.path)).is_absolute()
                    and target in files, f"Broken or out-of-scope link {raw} in {p}")
            linked.add(target)
            if p == catalog:
                listed[target] += 1
    missing = files - linked - {entry, config}
    require(not missing, f"Unlinked resources {missing}")
    guides = set((root / "references").glob("*.md"))
    require(guides and listed == Counter(guides), "List each guide once in the catalog")
    print(f"Checked {len(guides)} guides and {len(files)} files at {root}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("skill", nargs="?", type=Path, default=DEFAULT)
    try:
        check(parser.parse_args().skill)
    except (OSError, ValueError, SyntaxError) as error:
        parser.error(str(error))
