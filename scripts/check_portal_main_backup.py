"""Restore immutable main snapshot in isolation; keep no archive or password."""
import argparse
import json
from pathlib import Path
import secrets
import subprocess
import sys
import tempfile
from portal_backup import ROOT, validated_manifest, collect, seal, recover, save, restore

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("--source", type=Path, required=True)
source = parser.parse_args().source.resolve(strict=True)
manifest = validated_manifest(ROOT / "docs/portal-main-manifest.json")
unsafe = (".env", ".git/config", "../escape", ".github/../escape", ".github/.env",
          "x/.nojekyll", "/absolute", "x//y", ".github", "x/./y")
with tempfile.TemporaryDirectory() as tmp:
    temp = Path(tmp)
    password = secrets.token_urlsafe(32).encode()
    archive = temp / "main.enc"
    save(archive, seal(collect(source, manifest), password))
    target = temp / "restored"
    restore(target, recover(archive.read_bytes(), password, manifest))
    actual = {p.relative_to(target).as_posix() for p in target.rglob("*") if p.is_file()}
    assert actual == set(manifest["files"])
    assert all((source / p).read_bytes() == (target / p).read_bytes() for p in actual)
    subprocess.run([sys.executable, str(target / ".github/check_portal.py")], check=True)
    for path in unsafe:
        bad = temp / "bad.json"
        bad.write_text(json.dumps({**manifest, "files": {path: "0" * 40}}))
        try:
            validated_manifest(bad)
        except ValueError:
            continue
        raise AssertionError(f"Unsafe manifest accepted: {path}")
print(f"OK: {len(manifest['files'])} main files restored; original integrity check; {len(unsafe)} unsafe paths rejected.")
