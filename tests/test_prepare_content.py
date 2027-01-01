"""Exercise the local incremental path, exclusions, timestamps, and EJS templates."""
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

            def git(*args, env=None):
                subprocess.run(
                    ["git", "-C", repo, *args],
                    check=True,
                    capture_output=True,
                    env=env,
                )

            git("init")
            for name in ["clean.md", "working edit.md", "staged.md"]:
                (repo / name).write_text("original")
            git("add", ".")
            git(
                "-c", "user.name=Fixture", "-c", "user.email=fixture@example.org",
                "-c", "commit.gpgsign=false", "commit", "-m", "fixture",
            )
            for name in ["working edit.md", "staged.md"]:
                (repo / name).write_text("revised")
                os.utime(repo / name, (1700000000, 1700000000))
            git("add", "staged.md")
            os.utime(repo / "clean.md", (1700000000, 1700000000))
            subprocess.run(
                [site / "scripts/prepare-content"],
                check=True,
                env=dict(os.environ, CONTENT_REPO_ROOT=str(repo)),
            )
            posts = site / "site/source/_posts"
            for name in ["working edit.md", "staged.md"]:
                self.assertEqual((posts / name).stat().st_mtime, 1700000000)
                self.assertEqual((posts / name).read_text(), "revised")
            commit = subprocess.check_output(["git", "-C", repo, "log", "-1", "--format=%ct"])
            self.assertEqual((posts / "clean.md").stat().st_mtime, int(commit))

    def test_excludes_github_and_gitignore_and_matches_single_pass_timestamps(self):
        root = Path(__file__).resolve().parents[1]
        with tempfile.TemporaryDirectory() as temp:
            site = Path(temp) / "site"
            repo = Path(temp) / "content"
            (site / "scripts").mkdir(parents=True)
            shutil.copy2(root / "scripts/prepare-content", site / "scripts")
            shutil.copy2(root / "site-content-excludes.txt", site)
            repo.mkdir()

            def git(*args, commit_date=None):
                env = dict(os.environ)
                if commit_date is not None:
                    env["GIT_AUTHOR_DATE"] = commit_date
                    env["GIT_COMMITTER_DATE"] = commit_date
                subprocess.run(
                    ["git", "-C", repo, *args],
                    check=True,
                    capture_output=True,
                    env=env,
                )

            git("init")
            (repo / ".github" / "diagrams").mkdir(parents=True)
            (repo / ".github" / "diagrams" / "test.tla").write_text("MODULE Test ====")
            (repo / ".github" / "README.md").write_text("# Internal workflow notes")
            (repo / ".gitignore").write_text("*.tmp\n")
            (repo / "Natural Healing").mkdir(parents=True)
            (repo / "Natural Healing" / "STYLE-GUIDE.md").write_text("Guide")
            (repo / "Natural Healing" / "Older Post.md").write_text("v1")
            (repo / "Natural Healing" / "Updated Post.md").write_text("v1")
            git("add", ".")
            git(
                "-c", "user.name=Fixture", "-c", "user.email=fixture@example.org",
                "-c", "commit.gpgsign=false", "commit", "-m", "first",
                commit_date="1710000000 +0000",
            )

            (repo / "Natural Healing" / "Updated Post.md").write_text("v2")
            git("add", "Natural Healing/Updated Post.md")
            git(
                "-c", "user.name=Fixture", "-c", "user.email=fixture@example.org",
                "-c", "commit.gpgsign=false", "commit", "-m", "second",
                commit_date="1720000000 +0000",
            )

            # Set working tree mtimes to a sentinel value to ensure prepare-content restores git mtimes
            for rel in ["Natural Healing/Older Post.md", "Natural Healing/Updated Post.md"]:
                os.utime(repo / rel, (1600000000, 1600000000))

            subprocess.run(
                [site / "scripts/prepare-content"],
                check=True,
                env=dict(os.environ, CONTENT_REPO_ROOT=str(repo)),
            )

            posts = site / "site/source/_posts"
            self.assertFalse((posts / ".github").exists())
            self.assertFalse((posts / ".gitignore").exists())
            self.assertFalse((posts / "Natural Healing" / "STYLE-GUIDE.md").exists())

            for rel in ["Natural Healing/Older Post.md", "Natural Healing/Updated Post.md"]:
                expected = int(
                    subprocess.check_output(
                        ["git", "-C", repo, "log", "-1", "--format=%ct", "--", rel]
                    ).strip()
                )
                self.assertEqual(int((posts / rel).stat().st_mtime), expected)

            self.assertEqual(int((posts / "Natural Healing/Older Post.md").stat().st_mtime), 1710000000)
            self.assertEqual(int((posts / "Natural Healing/Updated Post.md").stat().st_mtime), 1720000000)


class TemplatesAndConfig(unittest.TestCase):
    def test_ejs_templates_have_no_broken_github_or_rss_links(self):
        root = Path(__file__).resolve().parents[1]
        layout_dir = root / "site/themes/wiki/layout"
        ejs_files = list(layout_dir.rglob("*.ejs"))
        self.assertTrue(ejs_files, "Expected EJS templates in wiki theme")

        for path in ejs_files:
            content = path.read_text(encoding="utf-8")
            self.assertNotIn("/site/source/_posts/", content, f"Stale _posts path in {path}")
            self.assertNotIn("/site/source/${post.source}", content, f"Stale site/source path in {path}")
            self.assertNotIn("rss2.xml", content, f"Broken rss2.xml reference in {path}")
            self.assertNotIn("myFunction3", content, f"Dead myFunction3 handler in {path}")

        article = (layout_dir / "common/article.ejs").read_text(encoding="utf-8")
        self.assertIn("/new/${branch}", article)
        self.assertIn("/edit/${file_path}", article)
        self.assertIn("/commits/${file_path}", article)
        self.assertIn("/blob/${file_path}", article)
        self.assertIn("_posts", article)

    def test_no_zero_byte_submit_js(self):
        root = Path(__file__).resolve().parents[1]
        self.assertFalse((root / "site/themes/wiki/source/functions/api/submit.js").exists())
