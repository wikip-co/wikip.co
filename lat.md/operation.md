# Build from the intended content revision

Stage a clean, exclusion-filtered Markdown tree from `wikip-co/content` and render static pages reproducibly.

### Source resolution and exclusion rules

[[scripts/prepare-content]] selects the content checkout in strict priority order: `CONTENT_REPO_ROOT`, sibling `../content`, or managed `.build/content-repo`.

- **Dirty-checkout protection:** Refuses to overwrite a managed checkout with uncommitted edits, and refuses to write over a legacy nested Git checkout at `site/source/_posts/.git`.
- **Exclusions:** Mirrors with `rsync -a --delete --delete-excluded` using [[site-content-excludes.txt]], stripping `.github/`, `.github/**`, `.gitignore`, and `Natural Healing/STYLE-GUIDE.md`.
- **Single-pass timestamps:** Runs one `git log --format='COMMIT %ct' --name-only -- '*.md'` pass (~6 ms for ~3,207 Markdown files) to restore commit mtimes on clean tracked files while leaving staged and unstaged edits untouched so Hexo invalidates cached pages.

### Local build, templates, and CI publication

[[scripts/build-site]] guards `public/.git`, runs [[scripts/prepare-content]], installs locked Node dependencies (`npm ci`), and runs `hexo clean` then `hexo build`.

- **Wiki theme links:** `site/themes/wiki/layout/common/article.ejs` strips `_posts/` so Edit (`/edit/`), History (`/commits/`), Source (`/blob/`), and New (`/new/`) links target `wikip-co/content` cleanly; the broken `<h1>` `/rss2.xml` (`myFunction3`) handler and 0-byte `submit.js` are removed.
- **CI gate & logging:** `.github/workflows/generator.yml` runs `python3 -m unittest discover -s tests` first, builds on Node 20, and records the exact `content_sha` in outputs and commit messages.
- **No-op Docker skip:** On `repository_dispatch` or `workflow_dispatch` runs with zero diff in `wikip-co/public`, CI logs `No public changes to publish` and skips the Node 20 Alpine `Dockerfile` build/push.

## Troubleshooting and verification

Verify preparation rules and EJS template invariants offline before diagnosing stale builds or broken links.

- **Preparation tests:** [[tests/test_prepare_content.py#Preparation]] tests single-pass mtime restoration, clean vs. dirty/staged mtime preservation, and `.github/` + `.gitignore` + `STYLE-GUIDE.md` exclusions in a disposable repo.
- **Template & config tests:** [[tests/test_prepare_content.py#TemplatesAndConfig]] asserts valid `wikip-co/content` links (no `/site/source/_posts/`), zero `rss2.xml` / `myFunction3` references, and absence of `submit.js`.
- **Delivery check:** Compare the rendered page and its citation/edit links against the published `content_sha`; a green workflow run alone does not prove CDN delivery.
- See [[diagrams|the system views]] and [[lat|the component overview]].
