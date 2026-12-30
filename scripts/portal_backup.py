"""Encrypted, manifest-pinned portal source backup; never deploys or overwrites."""
import argparse
import base64
import getpass
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import re
import secrets
import sys

from cryptography.exceptions import InvalidTag
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives.kdf.scrypt import Scrypt

MAGIC = b"MCIPORTAL01"
HEADER_SIZE = len(MAGIC) + 16 + 12
LIMIT = 16 * 1024 * 1024
ROOT = Path(__file__).resolve().parents[1]
DEFAULT_MANIFEST = ROOT / "docs/portal-backup-manifest.json"

def git_blob(data):
    return hashlib.sha1(f"blob {len(data)}\0".encode() + data).hexdigest()

def safe_manifest_path(p):
    parts = PurePosixPath(p).parts
    if not parts or p != PurePosixPath(p).as_posix():
        return False
    if p == ".nojekyll":
        return True
    if parts[0] == ".github":
        parts = parts[1:]
    return bool(parts) and all(re.fullmatch(r"[a-zA-Z0-9_-][a-zA-Z0-9_.-]*", s) for s in parts)

def validated_manifest(path):
    m = json.loads(path.read_text(encoding="utf-8"))
    if m.get("schema") != 1 or m.get("scope") != "portal_publico":
        raise ValueError("Invalid manifest scope")
    if not re.fullmatch(r"[a-f0-9]{40}", m.get("commit", "")):
        raise ValueError("Invalid commit")
    files = m["files"]
    if not isinstance(files, dict) or not 1 <= len(files) <= 500:
        raise ValueError("Invalid file list")
    for p, sha in files.items():
        if (not safe_manifest_path(p) or
                not re.fullmatch(r"[a-f0-9]{40}", sha)):
            raise ValueError("Unsafe path or blob hash")
    return m

def key(password, salt):
    if len(password) < 20:
        raise ValueError("Use a strong passphrase of at least 20 characters")
    return Scrypt(salt=salt, length=32, n=2**17, r=8, p=1).derive(password)

def seal(payload, password):
    if len(payload) > LIMIT:
        raise ValueError("Archive exceeds size limit")
    salt, nonce = secrets.token_bytes(16), secrets.token_bytes(12)
    header = MAGIC + salt + nonce
    return header + AESGCM(key(password, salt)).encrypt(nonce, payload, header)

def unseal(blob, password):
    if not blob.startswith(MAGIC) or not HEADER_SIZE + 16 <= len(blob) <= LIMIT + HEADER_SIZE + 16:
        raise ValueError("Invalid archive format or size")
    header = blob[:HEADER_SIZE]
    return AESGCM(key(password, header[len(MAGIC):len(MAGIC)+16])).decrypt(
        header[-12:], blob[HEADER_SIZE:], header)

def collect(root, manifest):
    data = {}
    root = root.resolve(strict=True)
    total = 0
    for p, sha in manifest["files"].items():
        target = root / p
        if not target.is_file() or any((root / Path(*PurePosixPath(p).parts[:i])).is_symlink()
                                      for i in range(1, len(PurePosixPath(p).parts)+1)):
            raise ValueError(f"Missing file or symlink: {p}")
        if target.stat().st_size > LIMIT:
            raise ValueError("File exceeds size limit")
        content = target.read_bytes()
        total += len(content)
        if total > LIMIT or git_blob(content) != sha:
            raise ValueError(f"Size or pinned blob mismatch: {p}")
        data[p] = base64.b64encode(content).decode("ascii")
    return json.dumps({"manifest": manifest, "data": data}, sort_keys=True).encode()

def recover(blob, password, expected):
    obj = json.loads(unseal(blob, password))
    if obj["manifest"] != expected or set(obj["data"]) != set(expected["files"]):
        raise ValueError("Manifest or file set mismatch")
    result = {}
    for p, sha in expected["files"].items():
        raw = base64.b64decode(obj["data"][p], validate=True)
        if git_blob(raw) != sha:
            raise ValueError(f"Blob mismatch: {p}")
        result[p] = raw
    return result

def outside(path, root):
    if any(path.resolve().is_relative_to(r.resolve()) for r in (root, ROOT)):
        raise ValueError("Output must be outside source/repository")
    if path.exists() or path.is_symlink():
        raise FileExistsError("Output must not exist")
    return path

def save(path, blob):
    with os.fdopen(os.open(path, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600), "wb") as fd:
        fd.write(blob)
        fd.flush()
        os.fsync(fd.fileno())

def restore(path, files):
    path.mkdir(mode=0o700, parents=False, exist_ok=False)
    for name, data in files.items():
        target = path / name
        target.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
        save(target, data)

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--manifest", type=Path, default=DEFAULT_MANIFEST)
    parser.add_argument("--root", type=Path, default=ROOT)
    sub = parser.add_subparsers(dest="action", required=True)
    a = sub.add_parser("create"); a.add_argument("archive", type=Path)
    a = sub.add_parser("restore"); a.add_argument("archive", type=Path); a.add_argument("destination", type=Path)
    args = parser.parse_args()
    manifest = validated_manifest(args.manifest)
    if not sys.stdin.isatty():
        raise ValueError("Interactive terminal required; never pass secrets in command arguments")
    password = getpass.getpass("Backup passphrase: ").encode()
    if args.action == "create":
        if password != getpass.getpass("Confirm passphrase: ").encode():
            raise ValueError("Passphrases differ")
        path = outside(args.archive, args.root)
        blob = seal(collect(args.root, manifest), password)
        save(path, blob)
    else:
        path = outside(args.destination, args.root)
        if args.archive.stat().st_size > LIMIT + HEADER_SIZE + 16:
            raise ValueError("Archive exceeds size limit")
        restore(path, recover(args.archive.read_bytes(), password, manifest))
    print(f"OK: {args.action}, {len(manifest['files'])} files, commit {manifest['commit']}")

if __name__ == "__main__":
    try:
        main()
    except (ValueError, KeyError, InvalidTag, OSError) as exc:
        print(f"Backup operation refused: {type(exc).__name__}", file=sys.stderr)
        sys.exit(2)
