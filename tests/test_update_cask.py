import copy
import hashlib
import importlib.util
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("update_cask", ROOT / "scripts/update-cask.py")
update = importlib.util.module_from_spec(spec)
spec.loader.exec_module(update)


def fixture(architectures=("arm64", "x86_64"), tag="v0.1.0"):
    number = update.version(tag)
    assets, downloads = [], {}
    for arch in architectures:
        name = update.filename(number, arch)
        url = f"{update.BASE}/{tag}/{name}"
        package = b"xar!fixture-installer-" + arch.encode()
        downloads[url] = package
        downloads[url + ".sha256"] = (hashlib.sha256(package).hexdigest() + "  " + name + "\n").encode()
        for suffix in ("", ".sha256"):
            assets.append({"name": name + suffix, "browser_download_url": url + suffix})
    return {"tag_name": tag, "draft": False, "prerelease": False, "assets": assets}, downloads


class CaskTests(unittest.TestCase):
    def manifest(self, architectures=("arm64", "x86_64"), tag="v0.1.0"):
        release, downloads = fixture(architectures, tag)
        return update.released_manifest(release, lambda url, limit: downloads[url])

    def test_dual_arch_release_uses_real_hashes_pkg_receipt_and_preserves_user_data(self):
        value = self.manifest()
        cask = update.render(value)
        self.assertIn('arch arm: "arm64", intel: "x86_64"', cask)
        for asset in value["architectures"].values():
            self.assertIn(asset["sha256"], cask)
        self.assertIn('pkg "sloppy-cli-#{version}-macos-#{arch}.pkg"', cask)
        self.assertIn('quit:    "dev.sloppy.plugins-management"', cask)
        self.assertIn('pkgutil: "^dev\\\\.sloppy\\\\.cli$"', cask)
        self.assertNotIn("zap", cask)
        self.assertNotIn("dev.sloppy.assistant", cask)
        self.assertNotIn(":no_check", cask)

    def test_single_arch_release_does_not_send_other_macs_the_wrong_installer(self):
        for architecture in update.ARCHITECTURES:
            cask = update.render(self.manifest((architecture,)))
            self.assertIn(f"depends_on arch: :{architecture}", cask)
            self.assertNotIn("#{arch}", cask)
            self.assertIn(f"macos-{architecture}.pkg", cask)

    def test_bad_release_metadata_and_missing_checksum_fail_before_publication(self):
        release, downloads = fixture()
        for field in ("draft", "prerelease"):
            bad = {**release, field: True}
            with self.assertRaisesRegex(ValueError, "published stable"):
                update.released_manifest(bad, lambda *_: self.fail("must not download drafts"))
        bad = {**release, "tag_name": 'v0.1.0#{system("bad")}' }
        with self.assertRaises(ValueError):
            update.released_manifest(bad)
        bad = {**release, "assets": release["assets"][:1]}
        with self.assertRaisesRegex(ValueError, "missing.*sha256"):
            update.released_manifest(bad)
        bad = copy.deepcopy(release)
        bad["assets"][0]["browser_download_url"] = "https://example.invalid/installer.pkg"
        with self.assertRaisesRegex(ValueError, "Unexpected"):
            update.released_manifest(bad)
        with self.assertRaisesRegex(ValueError, "no supported"):
            update.released_manifest({**release, "assets": []})

    def test_corrupted_download_and_wrong_checksum_filename_are_rejected(self):
        release, downloads = fixture(("arm64",))
        url = next(url for url in downloads if not url.endswith("sha256"))
        downloads[url] += b"corruption"
        with self.assertRaisesRegex(ValueError, "SHA-256 mismatch"):
            update.released_manifest(release, lambda url, _: downloads[url])
        downloads[url + ".sha256"] = b"a" * 64 + b"  other.pkg\n"
        with self.assertRaisesRegex(ValueError, "Invalid checksum"):
            update.released_manifest(release, lambda url, _: downloads[url])

    def test_updates_are_idempotent_preserve_manual_edits_and_reject_mutable_versions(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            self.assertIsNone(update.check(root))
            value = self.manifest(("arm64",))
            update.publish(root, value)
            before = [file.read_bytes() for file in update.paths(root)]
            update.publish(root, value)
            self.assertEqual(before, [file.read_bytes() for file in update.paths(root)])
            changed = copy.deepcopy(value)
            changed["architectures"]["arm64"]["sha256"] = "0" * 64
            with self.assertRaisesRegex(ValueError, "immutable"):
                update.publish(root, changed)
            self.assertEqual(before, [file.read_bytes() for file in update.paths(root)])
            # Adding an Intel build later is safe if the original asset is immutable.
            update.publish(root, self.manifest())
            update.publish(root, self.manifest(tag="v0.2.0"))
            with self.assertRaisesRegex(ValueError, "downgrade"):
                update.publish(root, value)
            _, cask = update.paths(root)
            cask.write_text(cask.read_text() + "# manual edit\n")
            with self.assertRaisesRegex(ValueError, "manual edits"):
                update.publish(root, self.manifest(tag="v0.3.0"))
            self.assertTrue(cask.read_text().endswith("# manual edit\n"))

    @unittest.skipUnless(shutil.which("ruby"), "Ruby syntax check requires Ruby")
    def test_generated_casks_parse_as_ruby_on_each_architecture(self):
        with tempfile.TemporaryDirectory() as temporary:
            file = Path(temporary) / "sloppy-cli.rb"
            for architectures in [("arm64",), ("x86_64",), update.ARCHITECTURES]:
                file.write_text(update.render(self.manifest(architectures)))
                result = subprocess.run(["ruby", "-c", str(file)], capture_output=True, text=True)
                self.assertEqual(result.returncode, 0, result.stderr)


if __name__ == "__main__":
    unittest.main()
