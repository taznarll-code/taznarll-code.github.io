"""Isolated round-trip and fail-closed tests; no persistent archive or key."""
import argparse
from pathlib import Path
import tempfile
import secrets
import subprocess
import sys
from cryptography.exceptions import InvalidTag
from portal_backup import (ROOT, DEFAULT_MANIFEST, validated_manifest, collect, seal,
                           recover, save, restore, outside)

def rejects(fn, error):
    try:
        fn()
    except error:
        return
    raise AssertionError("Unexpected successful operation")

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("--source", type=Path, default=ROOT)
args = parser.parse_args()
source = args.source.resolve()
manifest = validated_manifest(DEFAULT_MANIFEST)
password = secrets.token_urlsafe(32).encode()
payload = collect(source, manifest)
with tempfile.TemporaryDirectory() as tmp:
    temp = Path(tmp)
    archive = temp / "portal.enc"
    blob = seal(payload, password)
    save(archive, blob)
    assert archive.stat().st_mode & 0o777 == 0o600
    assert seal(payload, password) != blob
    files = recover(archive.read_bytes(), password, manifest)
    target = temp / "restored"
    restore(target, files)
    assert set(p.relative_to(target).as_posix() for p in target.rglob("*") if p.is_file()) == set(manifest["files"])
    assert all((source / p).read_bytes() == (target / p).read_bytes() for p in files)
    for script in ("check_portal.py", "check_privacy.py", "check_portal_preview.py", "check_portal_http.py"):
        subprocess.run([sys.executable, str(target / "scripts" / script)], check=True)
    subprocess.run(["node", str(target / "scripts/check_recetario.cjs")], check=True)
    rejects(lambda: recover(blob, secrets.token_urlsafe(32).encode(), manifest), InvalidTag)
    rejects(lambda: recover(blob[:-1] + bytes([blob[-1] ^ 1]), password, manifest), InvalidTag)
    rejects(lambda: recover(blob[:12], password, manifest), ValueError)
    rejects(lambda: save(archive, blob), FileExistsError)
    rejects(lambda: restore(target, files), FileExistsError)
    rejects(lambda: outside(ROOT / "backup.enc", ROOT), ValueError)
    rejects(lambda: recover(blob, password, {**manifest, "commit": "0"*40}), ValueError)
    p = next(iter(files))
    (target / p).write_bytes(b"modified")
    rejects(lambda: collect(target, manifest), ValueError)
print(f"OK: {len(manifest['files'])} files restored byte-for-byte; five restored regression suites; 8 negative checks; no persistent archive or key.")
