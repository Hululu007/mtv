"""Regression tests for scripts/sync_baidu.py.

Covers the 2026-12-05 workflow failure: the iOS platform takes the
preserving upload path (it keeps its permanent share and prunes older
versions once the current package is verified in place), and that path
rejected every real share because its host guard checked
``pan.baidu.cn`` while Baidu share links live on ``pan.baidu.com``.
The Baidu step then failed with "Keep-old mode requires the existing
managed folder and permanent share" even though the share was fine.

All network and BaiduPCS-Go calls are mocked; nothing here touches
the network or the real Baidu account.
"""

import hashlib
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import sync_baidu as m

CONTENT = b"ios fixture package" * 100
DIGEST = hashlib.sha256(CONTENT).hexdigest()
SIZE = len(CONTENT)
NAME = "MarcoMovie-0.8.0-ios-iphone-ipad-unsigned.ipa"
VERSION = "0.8.0"
RELEASE_URL = ("https://github.com/Pilipala9919/MarcoMovie/releases/download/"
               f"ios-v{VERSION}/{NAME}")
SOURCE = (NAME, RELEASE_URL, SIZE, DIGEST, VERSION)


def fake_published_bytes(url, limit):
    if url == f"https://api.github.com/repos/Pilipala9919/MarcoMovie/releases/tags/ios-v{VERSION}":
        release = {
            "tag_name": f"ios-v{VERSION}",
            "draft": False,
            "prerelease": False,
            "published_at": "2026-12-04T00:00:00Z",
            "assets": [
                {"name": NAME, "state": "uploaded",
                 "browser_download_url": RELEASE_URL, "size": SIZE,
                 "digest": "sha256:" + DIGEST},
                {"name": NAME + ".sha256", "state": "uploaded",
                 "browser_download_url": RELEASE_URL + ".sha256"},
            ],
        }
        return json.dumps(release).encode("utf-8")
    if url == RELEASE_URL + ".sha256":
        return f"{DIGEST}  {NAME}\n".encode("ascii")
    raise AssertionError(f"unexpected published_bytes call: {url}")


class IosPreservingPathTests(unittest.TestCase):
    def _manifest(self, share_url):
        return {"ios": {"folder": "/MarcoMovie/iOS", "share_url": share_url,
                        "code": "ic9r", "file": NAME, "version": VERSION,
                        "sha256": DIGEST}}

    def test_ios_accepts_real_baidu_share_url(self):
        """The workflow failure: a real pan.baidu.com share must pass."""
        manifest = self._manifest(
            "https://pan.baidu.com/s/1rj7ew3mFNk-JewosYWb4Jw?pwd=ic9r")
        with tempfile.TemporaryDirectory() as tmpdir, \
                patch.object(m, "published_bytes", side_effect=fake_published_bytes), \
                patch.object(m, "download_with_fallback",
                             side_effect=lambda key, source, local: Path(local).write_bytes(CONTENT)), \
                patch.object(m, "list_folder_entries",
                             return_value=[{"name": NAME, "type": "file", "size": SIZE}]), \
                patch.object(m, "checked_remote_file") as checked, \
                patch.object(m, "prune_stale_files") as prune, \
                patch.object(m, "upload_file") as upload:
            entry = m.sync_platform("ios", "/MarcoMovie/iOS", SOURCE,
                                    manifest, tmpdir, dry_run=False)
        self.assertEqual(entry, manifest["ios"])
        checked.assert_called_once_with("/MarcoMovie/iOS", NAME, SIZE)
        prune.assert_called_once_with("/MarcoMovie/iOS", NAME)
        upload.assert_not_called()

    def test_preserving_guard_rejects_wrong_host(self):
        """Only pan.baidu.com is a Baidu share host; anything else fails."""
        manifest = self._manifest(
            "https://pan.baidu.cn/s/1rj7ew3mFNk-JewosYWb4Jw?pwd=ic9r")
        with tempfile.TemporaryDirectory() as tmpdir, \
                patch.object(m, "published_bytes", side_effect=fake_published_bytes):
            with self.assertRaises(m.BaiduError):
                m.sync_preserving_files("ios", "/MarcoMovie/iOS", SOURCE,
                                        manifest, tmpdir, dry_run=False)

    def test_no_baidu_cn_host_in_script(self):
        """Static pin: the .cn host that broke the workflow must not return."""
        text = Path(m.__file__).read_text(encoding="utf-8")
        self.assertNotIn("pan.baidu.cn", text)
        self.assertIn('share.netloc != "pan.baidu.com"', text)


class StaleManifestTests(unittest.TestCase):
    """2026-12-14: Baidu mobile 0.7.22 was uploaded by hand after the
    workflow upload timed out three runs in a row, but the manifest
    still said 0.7.21. The old logic trusted the manifest, so the next
    run would have deleted the good 0.7.22 and re-uploaded into the
    same timeout, leaving the folder empty. The folder is the truth:
    a same-name file with the exact published size is already synced,
    whatever the manifest says; only a wrong-size copy is removed.
    """

    MOBILE_NAME = "MarcoMovie-0.7.22-android-mobile.apk"
    MOBILE_SOURCE = (MOBILE_NAME,
                     "https://github.com/Pilipala9919/MarcoMovie/releases/"
                     "download/android-mobile-v0.7.22/" + MOBILE_NAME,
                     SIZE, DIGEST, "0.7.22")

    def _stale_manifest(self):
        return {"android-mobile": {
            "folder": "/MarcoMovie/手机版",
            "share_url": "https://pan.baidu.com/s/17ZJU3P6aok-3Rm5vBwsa0Q?pwd=ber2",
            "code": "ber2",
            "file": "MarcoMovie-0.7.21-android-mobile.apk",
            "version": "0.7.21", "sha256": "0" * 64}}

    def test_right_size_file_with_stale_manifest_is_not_reuploaded(self):
        manifest = self._stale_manifest()
        with tempfile.TemporaryDirectory() as tmpdir, \
                patch.object(m, "ensure_folder"), \
                patch.object(m, "list_folder", return_value=[
                    (self.MOBILE_NAME, "file"),
                    ("MarcoMovie-0.7.21-android-mobile.apk", "file")]), \
                patch.object(m, "remote_file_size", return_value=SIZE), \
                patch.object(m, "download_with_fallback") as download, \
                patch.object(m, "upload_file") as upload, \
                patch.object(m, "remove_files") as remove:
            entry = m.sync_platform("android-mobile", "/MarcoMovie/手机版",
                                    self.MOBILE_SOURCE, manifest, tmpdir,
                                    dry_run=False)
        download.assert_not_called()
        upload.assert_not_called()
        # Only the previous version is pruned; the good file stays.
        remove.assert_called_once_with(
            "/MarcoMovie/手机版", ["MarcoMovie-0.7.21-android-mobile.apk"])
        self.assertEqual(entry["file"], self.MOBILE_NAME)
        self.assertEqual(entry["version"], "0.7.22")
        self.assertEqual(entry["sha256"], DIGEST)
        self.assertEqual(entry["share_url"],
                         manifest["android-mobile"]["share_url"])

    def test_wrong_size_same_name_file_is_replaced(self):
        manifest = self._stale_manifest()
        listings = [[(self.MOBILE_NAME, "file")],
                    [(self.MOBILE_NAME, "file")]]
        with tempfile.TemporaryDirectory() as tmpdir, \
                patch.object(m, "ensure_folder"), \
                patch.object(m, "list_folder", side_effect=listings), \
                patch.object(m, "remote_file_size", return_value=SIZE - 1), \
                patch.object(m, "download_with_fallback",
                             side_effect=lambda key, source, local:
                             Path(local).write_bytes(CONTENT)), \
                patch.object(m, "upload_file") as upload, \
                patch.object(m, "remove_files") as remove:
            entry = m.sync_platform("android-mobile", "/MarcoMovie/手机版",
                                    self.MOBILE_SOURCE, manifest, tmpdir,
                                    dry_run=False)
        remove.assert_called_once_with("/MarcoMovie/手机版",
                                       [self.MOBILE_NAME])
        upload.assert_called_once()
        self.assertEqual(entry["version"], "0.7.22")


if __name__ == "__main__":
    unittest.main()
