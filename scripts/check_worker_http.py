"""Read-only verification for the dedicated Worker test origin, never production."""
import argparse
import hashlib
import json
from pathlib import Path
import re
from urllib.error import HTTPError
from urllib.parse import urljoin, urlsplit
from urllib.request import build_opener, HTTPRedirectHandler, Request

class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        return None

def origin_only(value):
    parsed = urlsplit(value)
    if (parsed.scheme != "https" or not re.fullmatch(
            r"mci-portal-preview\.[a-z0-9-]+\.workers\.dev", parsed.netloc)
            or parsed.path not in ("", "/") or parsed.query or parsed.fragment):
        raise ValueError("Only dedicated mci-portal-preview workers.dev HTTPS origin is allowed.")
    return "https://" + parsed.netloc

def verify(origin, manifest, fetch):
    origin = origin_only(origin)
    errors = []
    def check_headers(path, headers):
        for name, value in manifest["headers_required"].items():
            if headers.get(name) != value:
                errors.append(f"{path}: missing/mismatched {name}")
        if headers.get("Set-Cookie") is not None:
            errors.append(f"{path}: unexpected cookie")
    for path, file in manifest["success"].items():
        status, headers, body = fetch(origin + path)
        if status != 200 or hashlib.sha256(body).hexdigest() != manifest["sha256"][file]:
            errors.append(f"{path}: response status/body differs")
        check_headers(path, headers)
    for path, target in manifest["redirects"].items():
        status, headers, _ = fetch(origin + path)
        if status not in (301, 302, 307, 308) or urljoin(origin + path, headers.get("Location", "")) != origin + target:
            errors.append(f"{path}: redirect differs")
    for path in manifest["not_found"]:
        status, headers, body = fetch(origin + path)
        if status != 404 or hashlib.sha256(body).hexdigest() != manifest["sha256"]["404.html"]:
            errors.append(f"{path}: expected custom 404")
        check_headers(path, headers)
    return errors

def fetch(url):
    try:
        response = build_opener(NoRedirect()).open(Request(url, headers={"User-Agent": "MCI-Preview-Check/1.0", "Accept-Encoding": "identity"}), timeout=15)
    except HTTPError as exc:
        response = exc
    with response:
        return response.status, response.headers, response.read(2_000_001)

if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--origin", required=True, help="Confirmed dedicated Workers preview URL")
    cli.add_argument("--manifest", type=Path, required=True)
    args = cli.parse_args()
    errors = verify(args.origin, json.loads(args.manifest.read_text()), fetch)
    if errors:
        print("\n".join(errors))
        raise SystemExit(2)
    print("OK: live preview response bytes, routes, redirects and required headers.")
