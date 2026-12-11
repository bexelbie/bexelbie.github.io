import copy
import io
import json
import subprocess
import tempfile
import unittest
import zipfile
from pathlib import Path

from render_comparison import compare_sites, prepare, render_report
from publish_render_report import validate_report, current_pull_request, read_report


class RenderingTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.base = self.root / "base"
        self.head = self.root / "head"
        self.base.mkdir()
        self.head.mkdir()

    def write(self, directory, name, content):
        path = directory / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(content if isinstance(content, bytes) else content.encode())

    def compare(self):
        return compare_sites(self.base, self.head, self.base, self.head)

    def test_inventory_and_real_content_changes(self):
        for directory in (self.base, self.head):
            self.write(directory, ".well-known/data", "same")
            for name in ("index.html", "main.css", "main.js", "image.png"):
                self.write(directory, name, b"before")
        self.assertEqual(self.compare()["status"], "unchanged")
        for name in ("index.html", "main.css", "main.js", "image.png"):
            self.write(self.head, name, b"after")
        self.write(self.base, "removed.html", "removed")
        self.write(self.head, "added.html", "added")
        report = self.compare()
        self.assertEqual(report["status"], "changed")
        self.assertEqual(report["added"], ["added.html"])
        self.assertEqual(report["removed"], ["removed.html"])
        self.assertEqual(report["changed"], ["image.png", "index.html", "main.css", "main.js"])

    def test_source_map_noise_does_not_hide_source_or_mapping_changes(self):
        for directory in (self.base, self.head):
            self.write(directory, "index.html", "same")
        base = {
            "version": 3,
            "sources": [
                f"file://{self.base}/assets/main.scss",
                "file:///tmp/jekyll-remote-theme-20261211-123-abc/_sass/theme.scss",
            ],
            "sourcesContent": ["a{}", "b{}"],
            "mappings": "AAAA",
        }
        head = copy.deepcopy(base)
        head["sources"] = [
            f"file://{self.head}/assets/main.scss",
            "file:///tmp/jekyll-remote-theme-20261211-456-def/_sass/theme.scss",
        ]
        self.write(self.base, "main.css.map", json.dumps(base))
        self.write(self.head, "main.css.map", json.dumps(head, indent=2))
        self.assertEqual(self.compare()["normalized_only"], ["main.css.map"])
        for key, value in (
            ("mappings", "BBBB"),
            ("sourcesContent", ["changed{}", "b{}"]),
            ("sources", ["https://example.com/different.scss"]),
        ):
            with self.subTest(key=key):
                changed = dict(head, **{key: value})
                self.write(self.head, "main.css.map", json.dumps(changed))
                self.assertEqual(self.compare()["changed"], ["main.css.map"])

    def test_feed_and_redirect_changes_are_not_ignored(self):
        for directory in (self.base, self.head):
            self.write(directory, "index.html", "same")
            self.write(directory, "feed.xml", "<feed><updated>before</updated></feed>")
            self.write(directory, "old/index.html", '<meta content="0;url=/before">')
        self.write(self.head, "feed.xml", "<feed><updated>after</updated></feed>")
        self.write(self.head, "old/index.html", '<meta content="0;url=/after">')
        self.assertEqual(self.compare()["changed"], ["feed.xml", "old/index.html"])

    def test_empty_output_and_symlinks_are_not_proof_of_equivalence(self):
        with self.assertRaises(ValueError):
            self.compare()
        self.write(self.base, "index.html", "same")
        self.write(self.head, "index.html", "same")
        (self.head / "linked").symlink_to(self.base / "index.html")
        with self.assertRaises(ValueError):
            self.compare()

    def test_artifact_diff_records_empty_files_and_missing_newlines(self):
        for directory in (self.base, self.head):
            self.write(directory, "index.html", "before")
        self.write(self.head, "index.html", "after")
        self.write(self.head, "empty.txt", "")
        output = self.root / "report"
        compare_sites(self.base, self.head, self.base, self.head, output)
        patch = (output / "diff.txt").read_text()
        self.assertIn("Added empty file", patch)
        self.assertIn("No newline at end of file", patch)
        self.assertIn("-before\n", patch)
        self.assertIn("+after\n", patch)

    def test_prepare_pins_shared_clock_and_theme_without_changing_sources(self):
        for directory in (self.base, self.head):
            self.write(directory, ".ruby-version", "3.4.13\n")
            self.write(directory, "_config.yml", "remote_theme: owner/theme@branch\n")
            subprocess.run(["git", "init", "--quiet", str(directory)], check=True)
            subprocess.run(["git", "-C", str(directory), "add", ".ruby-version", "_config.yml"], check=True)
        output = self.root / "inputs"
        prepare(self.base, self.head, output, lambda theme: "a" * 40)
        settings = json.loads((output / "settings.yml").read_text())
        self.assertEqual(settings["remote_theme"], "owner/theme@" + "a" * 40)
        self.assertIn("time", settings)
        self.assertEqual((self.base / "_config.yml").stat().st_mtime, (self.head / "_config.yml").stat().st_mtime)
        self.assertEqual((self.head / "_config.yml").read_text(), "remote_theme: owner/theme@branch\n")
        self.write(self.head, "_config.yml", "remote_theme: owner/other@branch\n")
        with self.assertRaises(ValueError):
            prepare(self.base, self.head, output, lambda theme: "a" * 40)

    def test_report_quotes_filenames_and_does_not_claim_approval(self):
        report = {
            "status": "changed", "base_sha": "a" * 40, "head_sha": "b" * 40,
            "base_count": 1, "head_count": 2, "added": ["```\n# injected"],
            "removed": [], "changed": [], "normalized_only": [],
        }
        text = render_report(report)
        self.assertNotIn("\n# injected", text)
        self.assertIn("Human review", text)


class PublicationTests(unittest.TestCase):
    def setUp(self):
        self.pr = {
            "state": "open", "user": {"login": "dependabot[bot]"},
            "head": {"sha": "b" * 40, "repo": {"full_name": "owner/repo"}},
            "base": {"sha": "a" * 40, "ref": "preview"},
        }
        self.report = {
            "status": "unchanged", "base_sha": "a" * 40, "head_sha": "b" * 40,
            "base_count": 1, "head_count": 1, "added": [], "removed": [],
            "changed": [], "normalized_only": [],
        }

    def test_only_current_same_repository_dependabot_pr_is_eligible(self):
        self.assertTrue(current_pull_request(self.pr, "owner/repo", "b" * 40))
        for key, value in (("state", "closed"), ("user", {"login": "someone"})):
            self.assertFalse(current_pull_request(dict(self.pr, **{key: value}), "owner/repo", "b" * 40))
        self.assertFalse(current_pull_request(self.pr, "other/repo", "b" * 40))
        self.assertFalse(current_pull_request(self.pr, "owner/repo", "c" * 40))

    def test_stale_or_contradictory_artifact_is_rejected(self):
        validate_report(self.report, self.pr)
        for changes in (
            {"head_sha": "c" * 40},
            {"base_sha": "c" * 40},
            {"changed": ["index.html"]},
            {"base_count": -1},
            {"head_count": 2},
        ):
            with self.subTest(changes=changes), self.assertRaises(ValueError):
                validate_report(dict(self.report, **changes), self.pr)

    def test_artifact_reads_only_the_named_json_member(self):
        archive = io.BytesIO()
        with zipfile.ZipFile(archive, "w") as zipped:
            zipped.writestr("report.json", json.dumps(self.report))
            zipped.writestr("../../untrusted.py", "raise Exception('must never execute')")
        self.assertEqual(read_report(archive.getvalue(), self.pr), self.report)
        archive = io.BytesIO()
        with zipfile.ZipFile(archive, "w") as zipped:
            zipped.writestr("../report.json", json.dumps(self.report))
        with self.assertRaises(ValueError):
            read_report(archive.getvalue(), self.pr)


if __name__ == "__main__":
    unittest.main()
