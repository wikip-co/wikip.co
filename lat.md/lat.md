# wikip.co

Build the static Hexo website from an isolated `wikip-co/content` checkout with filtered posts, fast timestamp restoration, and conditional CI/Docker publishing.

## Operating rule

Keep repository metadata and documentation outside `site/source/_posts` and verify exact `content_sha` provenance before releasing.

- **Inputs:** `wikip-co/content` Markdown checkout (`CONTENT_REPO_ROOT`, sibling `../content`, or managed `.build/content-repo`), [[site-content-excludes.txt]], and Hexo config/theme templates under `site/`.
- **Entry points:** Start at [[scripts/prepare-content]] for filtered single-pass staging or [[scripts/build-site]] for a full local Hexo build.
- **Safety stops:**
  - Rejects nested `.git` directories at `site/source/_posts` or `public`, and refuses to overwrite a dirty managed `.build/content-repo`.
  - Excludes `.github/`, `.github/**`, `.gitignore`, and `Natural Healing/STYLE-GUIDE.md` via [[site-content-excludes.txt]].
  - CI skips Docker build/push on no-op dispatch runs when `wikip-co/public` has no diff.
- **References:** See the [system handbook](https://wikip-co.github.io/wikip-research-project/) and [component diagrams](https://github.com/wikip-co/wikip.co/tree/main/docs/diagrams).

## Verification

Run the offline preparation and template tests before building, then confirm rendered pages match the intended content commit.

- Run `python3 -m unittest discover -s tests` ([[tests/test_prepare_content.py]]) to verify clean/dirty mtimes, `.github/` and `.gitignore` exclusions, fixed `wikip-co/content` Edit/History/Source/New links (stripping `_posts/`), removal of broken `/rss2.xml` (`myFunction3`), and absence of 0-byte `submit.js`.
- Check the logged `content_sha` in CI publish output and inspect the live page separately from workflow status.

## Explore

Trace one build from content preparation through Hexo rendering and conditional publication.

- [[operation|Build from the intended content revision]]
- [[diagrams|Architecture and behavior]]
- [All components](https://wikip-co.github.io/wikip-research-project/repositories/)
