#!/usr/bin/env python3
"""Pin a package to an existing public release and its downloaded checksum."""

import argparse
import hashlib
import json
from pathlib import Path
import re
import urllib.parse
import urllib.request


ROOT = Path(__file__).resolve().parents[1]
PACKAGES = {
    "emblem": ("Emblem", "Emblem-{version}.dmg", "Casks/emblem.rb"),
    "waystile": ("waystile", "Waystile-{version}-universal.zip", "Casks/waystile.rb"),
    "waystile-actions": (
        "waystile", "Waystile-Actions-{version}-universal.zip", "Casks/waystile-actions.rb"
    ),
    "thanos-review": ("thanos", "thanos-{version}.zip", "Formula/thanos-review.rb"),
}
VERSION = re.compile(r"(?:0|[1-9][0-9]*)\.(?:0|[1-9][0-9]*)\.(?:0|[1-9][0-9]*)(?:-[0-9A-Za-z.-]+)?")
RELEASE_HOSTS = frozenset({
    "api.github.com", "github.com", "release-assets.githubusercontent.com",
    "objects.githubusercontent.com",
})


def validate_url(url):
    if any(ord(char) <= 32 or ord(char) == 127 for char in url):
        raise ValueError("The release URL contains a control character or space")
    parsed = urllib.parse.urlsplit(url)
    if (parsed.scheme != "https" or parsed.hostname not in RELEASE_HOSTS
            or parsed.username is not None or parsed.password is not None
            or parsed.port not in (None, 443) or parsed.fragment):
        raise ValueError("Expected an HTTPS URL on a GitHub release host")
    return url


class ReleaseRedirectHandler(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        validate_url(newurl)
        return super().redirect_request(req, fp, code, msg, headers, newurl)


def valid_version(version):
    return len(version) <= 64 and VERSION.fullmatch(version) is not None


def request(url):
    opener = urllib.request.build_opener(ReleaseRedirectHandler())
    return opener.open(
        urllib.request.Request(validate_url(url), headers={"User-Agent": "kevincorvallis-homebrew-tap"}), timeout=60
    )


def replace_once(pattern, replacement, content):
    result, count = re.subn(pattern, replacement, content, count=0, flags=re.MULTILINE)
    if count != 1:
        raise ValueError("Expected one package field: " + pattern)
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("package", choices=PACKAGES)
    parser.add_argument("version", help="Release version without the leading v")
    args = parser.parse_args()
    if not valid_version(args.version):
        parser.error("Use a version such as 0.2.5 or 0.1.0-beta.2, without a leading v")

    repo, template, relative = PACKAGES[args.package]
    tag = "v" + args.version
    endpoint = "https://api.github.com/repos/kevincorvallis/" + repo + "/releases/tags/" + urllib.parse.quote(tag, safe="")
    with request(endpoint) as response:
        release = json.load(response)
    if release.get("draft") or release.get("tag_name") != tag:
        raise ValueError("Expected a published release with the requested tag")
    asset_name = template.format(version=args.version)
    assets = [asset for asset in release["assets"] if asset["name"] == asset_name]
    if len(assets) != 1:
        raise ValueError("Expected one release asset: " + asset_name)
    asset = assets[0]
    expected_url = "https://github.com/kevincorvallis/" + repo + "/releases/download/" + tag + "/" + asset_name
    if asset["browser_download_url"] != expected_url:
        raise ValueError("The release asset URL does not match the expected repository and filename")

    digest = hashlib.sha256()
    size = 0
    with request(expected_url) as response:
        while chunk := response.read(1024 * 1024):
            digest.update(chunk)
            size += len(chunk)
    checksum = digest.hexdigest()
    if size != asset["size"]:
        raise ValueError("The downloaded size does not match the release asset")
    if asset.get("digest") and asset["digest"] != "sha256:" + checksum:
        raise ValueError("The downloaded checksum does not match GitHub's asset digest")

    path = ROOT / relative
    current = path.read_text()
    updated = replace_once(r'^  sha256 "[0-9a-f]{64}"$', '  sha256 "' + checksum + '"', current)
    if args.package == "thanos-review":
        updated = replace_once(r'^  url "[^"\n]+"$', '  url "' + expected_url + '"', updated)
    else:
        updated = replace_once(r'^  version "[^"\n]+"$', '  version "' + args.version + '"', updated)
    # A beta is intentional only for the two Waystile packages and this exact version.
    if args.package in ("waystile", "waystile-actions"):
        allowlist = ROOT / "audit_exceptions/github_prerelease_allowlist.json"
        exceptions = json.loads(allowlist.read_text())
        if release.get("prerelease"):
            exceptions[args.package] = args.version
        else:
            exceptions.pop(args.package, None)
        allowlist.write_text(json.dumps(exceptions, indent=2) + "\n")
    elif release.get("prerelease"):
        raise ValueError("This package tracks stable releases only")
    if updated != current:
        path.write_text(updated)
        print("Updated " + relative)
    else:
        print("Already current: " + relative)
    print(asset_name + "  sha256:" + checksum)


if __name__ == "__main__":
    main()
