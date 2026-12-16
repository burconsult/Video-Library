"""Install the committed library locally, preserving unrecognised installations."""

import hashlib
import os
from pathlib import Path
import shutil
import subprocess
import tempfile

from check import DEFAULT, check

ROOT = DEFAULT.parents[1]
SKILL = DEFAULT.relative_to(ROOT).as_posix()


def git(*args):
    return subprocess.check_output(["git", "-C", str(ROOT), *args])


def committed(rev):
    files = {}
    for entry in git("ls-tree", "-r", "-z", f"{rev}:{SKILL}").split(b"\0"):
        if entry:
            meta, name = entry.split(b"\t", 1)
            mode, kind, digest = meta.split()
            if mode not in (b"100644", b"100755") or kind != b"blob":
                raise ValueError("Unexpected Git file type")
            files[name.decode()] = (mode == b"100755", digest.decode())
    return files


def snapshot(folder):
    if folder.is_symlink() or not folder.is_dir():
        raise ValueError(f"Expected a regular directory at {folder}")
    files = {}
    for path in folder.rglob("*"):
        if path.is_symlink() or not (path.is_file() or path.is_dir()):
            raise ValueError(f"Unexpected entry at {path}")
        if path.is_file():
            data = path.read_bytes()
            digest = hashlib.sha1(b"blob %d\0" % len(data) + data).hexdigest()
            files[path.relative_to(folder).as_posix()] = (bool(path.stat().st_mode & 0o111), digest)
    return files


def install():
    target = Path(os.environ.get("CODEX_HOME") or Path.home() / ".codex") / "skills" / DEFAULT.name
    if not target.is_absolute() or target.is_symlink() or DEFAULT.resolve() == target.resolve():
        raise ValueError("Use an absolute Codex home and a separate, non-symlink installation")
    check(DEFAULT)
    revision = git("rev-parse", "HEAD").decode().strip()
    wanted = committed(revision)
    if snapshot(DEFAULT) != wanted:
        raise ValueError("Commit or set aside local changes to the skill before installing")
    current = snapshot(target) if target.exists() else None
    if current == wanted:
        print(f"Already installed {revision[:12]} at {target}")
        return
    if current is not None:
        revisions = git("log", "--format=%H", revision, "--", SKILL).decode().splitlines()
        if not any(committed(r) == current for r in revisions):
            raise ValueError(f"Preserving an unfamiliar or edited installation at {target}")
    target.parent.mkdir(parents=True, exist_ok=True)
    # Keep staging outside skill discovery. Preserve the backup if rollback fails.
    temp = Path(tempfile.mkdtemp(dir=target.parent.parent, prefix=".video-stage-"))
    stage = temp / "next"
    old = temp / "previous"
    try:
        shutil.copytree(DEFAULT, stage, symlinks=True)
        if snapshot(stage) != wanted:
            raise ValueError("Staging changed the committed tree")
        if current is not None:
            if snapshot(target) != current:
                raise ValueError("Installation changed during staging")
            target.rename(old)
        if target.exists() or target.is_symlink():
            raise ValueError("Another installation appeared during staging")
        stage.rename(target)
    except BaseException:
        if old.exists() and not target.exists() and not target.is_symlink():
            try:
                old.rename(target)
            except OSError as error:
                raise ValueError(f"Could not restore the previous installation. Recover it from {old}") from error
        if old.exists():
            raise ValueError(f"Inspect the installation at {target}. Previous copy retained at {old}")
        shutil.rmtree(temp)
        raise
    shutil.rmtree(temp)
    print(f"Installed {revision[:12]} at {target}")


if __name__ == "__main__":
    try:
        install()
    except (OSError, ValueError, subprocess.CalledProcessError) as error:
        raise SystemExit(str(error)) from error
