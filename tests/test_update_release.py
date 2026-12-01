import contextlib
import hashlib
import importlib.util
import io
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
import urllib.request


spec = importlib.util.spec_from_file_location(
    "update_release", Path(__file__).resolve().parents[1] / "scripts/update-release.py"
)
release = importlib.util.module_from_spec(spec)
spec.loader.exec_module(release)


class ReleaseValidationTests(unittest.TestCase):
    def test_initial_urls_and_redirects_reject_untrusted_destinations(self):
        destinations = [
            "http://github.com/file", "ftp://github.com/file", "file:///etc/passwd",
            "https://github.com.evil.example/file", "https://evil.example/file",
            "https://github.com@evil.example/file", "https://user@github.com/file",
            "https://user:password@github.com/file", "https://github.com:8443/file",
            "https://github.com:invalid/file", "https://github.com/file#fragment",
            "https://github.com/\nfile", "https://github.com/ file",
        ]
        handler = release.ReleaseRedirectHandler()
        req = urllib.request.Request("https://github.com/original")
        for url in destinations:
            with self.subTest(url=url), self.assertRaises(ValueError):
                release.validate_url(url)
            with self.subTest(redirect=url), self.assertRaises(ValueError):
                handler.redirect_request(req, None, 302, "Found", {}, url)
            with self.subTest(request=url), patch.object(urllib.request.OpenerDirector, "open") as send:
                with self.assertRaises(ValueError):
                    release.request(url)
                send.assert_not_called()

    def test_signed_github_asset_redirects_remain_allowed(self):
        handler = release.ReleaseRedirectHandler()
        req = urllib.request.Request("https://github.com/original")
        for host in release.RELEASE_HOSTS:
            url = "https://" + host + "/asset?signature=abc%2F123&expires=456"
            with self.subTest(host=host):
                redirected = handler.redirect_request(req, None, 302, "Found", {}, url)
                self.assertEqual(redirected.full_url, url)

    def test_oversized_version_never_reaches_pattern_or_network(self):
        with patch.object(release, "VERSION") as pattern:
            self.assertFalse(release.valid_version("1.2.3-" + "a" * 10000))
            pattern.fullmatch.assert_not_called()
        with patch("sys.argv", ["update-release.py", "emblem", "1" * 65]), \
                patch.object(release, "request") as request, \
                contextlib.redirect_stderr(io.StringIO()):
            with self.assertRaises(SystemExit):
                release.main()
            request.assert_not_called()

    def test_release_metadata_and_checksum_must_match_before_edit(self):
        payload = b"verified release bytes"
        expected = "https://github.com/kevincorvallis/Emblem/releases/download/v0.2.5/Emblem-0.2.5.dmg"
        asset = {"name": "Emblem-0.2.5.dmg", "browser_download_url": expected,
                 "size": len(payload), "digest": "sha256:" + hashlib.sha256(payload).hexdigest()}
        cases = [
            {"browser_download_url": "https://github.com/another/repo/file"},
            {"size": len(payload) + 1},
            {"digest": "sha256:" + "0" * 64},
        ]
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "Casks").mkdir()
            package = root / "Casks/emblem.rb"
            original = '  version "0.2.4"\n  sha256 "' + "1" * 64 + '"\n'
            package.write_text(original)
            for mutation in cases:
                metadata = {"tag_name": "v0.2.5", "assets": [{**asset, **mutation}]}
                responses = [io.BytesIO(json.dumps(metadata).encode()), io.BytesIO(payload)]
                with self.subTest(mutation=mutation), patch.object(release, "ROOT", root), \
                        patch("sys.argv", ["update-release.py", "emblem", "0.2.5"]), \
                        patch.object(release, "request", side_effect=responses), \
                        self.assertRaises(ValueError):
                    release.main()
                self.assertEqual(package.read_text(), original)


if __name__ == "__main__":
    unittest.main()
