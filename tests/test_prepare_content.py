"""Exercise the local incremental path without modifying a real site."""
from pathlib import Path
import os
import shutil
import subprocess
import tempfile
import unittest


# @lat: [[lat.md/operation#Troubleshooting and verification]]
class Preparation(unittest.TestCase):
    def test_git_dates_only_apply_to_clean_files(self):
        root = Path(__file__).resolve().parents[1]
        with tempfile.TemporaryDirectory() as temp:
            site = Path(temp) / "site"
            repo = Path(temp) / "content"
            (site / "scripts").mkdir(parents=True)
            shutil.copy2(root / "scripts/prepare-content", site / "scripts")
            shutil.copy2(root / "site-content-excludes.txt", site)
            repo.mkdir()

            def git(*args):
                subprocess.run(["git", "-C", repo, *args], check=True, capture_output=True)

            git("init")
            for name in ["clean.md", "working edit.md", "staged.md"]:
                (repo / name).write_text("original")
            git("add", ".")
            git("-c", "user.name=Fixture", "-c", "user.email=fixture@example.org",
                "-c", "commit.gpgsign=false", "commit", "-m", "fixture")
            for name in ["working edit.md", "staged.md"]:
                (repo / name).write_text("revised")
                os.utime(repo / name, (1700000000, 1700000000))
            git("add", "staged.md")
            os.utime(repo / "clean.md", (1700000000, 1700000000))
            subprocess.run([site / "scripts/prepare-content"], check=True,
                           env=dict(os.environ, CONTENT_REPO_ROOT=str(repo)))
            posts = site / "site/source/_posts"
            for name in ["working edit.md", "staged.md"]:
                self.assertEqual((posts / name).stat().st_mtime, 1700000000)
                self.assertEqual((posts / name).read_text(), "revised")
            commit = subprocess.check_output(["git", "-C", repo, "log", "-1", "--format=%ct"])
            self.assertEqual((posts / "clean.md").stat().st_mtime, int(commit))
