"""Provenance fields required for every result file (PROTOCOL section 0, CLAUDE.md 9)."""
import datetime
import hashlib
import subprocess
from pathlib import Path

from . import PROTOCOL_TAG

ROOT = Path(__file__).resolve().parents[2]


def _git(*args):
    return subprocess.run(["git", "-C", str(ROOT), *args], capture_output=True, text=True,
                          check=True).stdout.strip()


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def sha256_tree(directory, suffixes=(".py",)):
    """Hash of (relative path, file hash) for all files with the given suffixes."""
    d = Path(directory)
    h = hashlib.sha256()
    for p in sorted(d.rglob("*")):
        if p.is_file() and p.suffix in suffixes and "__pycache__" not in p.parts:
            h.update(p.relative_to(d).as_posix().encode("ascii"))
            h.update(sha256_file(p).encode("ascii"))
    return h.hexdigest()


def provenance(config, seed, data_fingerprint, extra=None):
    rec = {
        "git_sha": _git("rev-parse", "HEAD"),
        "git_dirty": bool(_git("status", "--porcelain")),
        "timestamp_utc": datetime.datetime.now(datetime.timezone.utc)
                                           .strftime("%Y-%m-%dT%H:%M:%SZ"),
        "protocol_tag": PROTOCOL_TAG,
        "seed": seed,
        "config": config,
        "data_fingerprint": data_fingerprint,
    }
    if extra:
        rec.update(extra)
    return rec
