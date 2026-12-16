"""Prepare Night Shift in a new directory using an already installed HyperFrames package."""

import argparse
import hashlib
from pathlib import Path

TEMPLATE = Path(__file__).resolve().parents[1] / "assets/hyperframes/index.html"
GSAP = "dist/vendor/npm/gsap@3.14.2/dist/gsap.min.js"
EXPECTED = "c174bfce53a729418d57a8ad8625e7247c793a22fef8e2851e3cfa3de9cd8280"


def prepare(package, destination):
    script = (package / GSAP).read_bytes()
    if hashlib.sha256(script).hexdigest() != EXPECTED:
        raise ValueError("GSAP differs from the tested HyperFrames 0.10.46 copy. Review before using it.")
    html = TEMPLATE.read_text(encoding="utf-8")
    if html.count("<!-- LOCAL_GSAP -->") != 1:
        raise ValueError("Expected one local script placeholder")
    destination.mkdir()
    (destination / "gsap.min.js").write_bytes(script)
    entry = destination / "index.html"
    entry.write_text(html.replace("<!-- LOCAL_GSAP -->", '<script src="./gsap.min.js"></script>'),
                     encoding="utf-8")
    return entry


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("package", type=Path, help="Local path to node_modules/hyperframes (0.10.46)")
    parser.add_argument("destination", type=Path, help="New subdirectory of an existing project")
    args = parser.parse_args()
    try:
        print(prepare(args.package, args.destination))
    except (OSError, ValueError) as error:
        parser.error(str(error))
