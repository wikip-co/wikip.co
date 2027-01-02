# wikip.co

[Published guide](https://wikip-co.github.io/wikip.co/) · [Component guide](lat.md/lat.md) · [Research handbook](https://wikip-co.github.io/wikip-research-project/) · [Diagrams](docs/diagrams/README.md)

Static Hexo site builder, content-preparation pipeline, and CI/Docker publisher for the `wikip.co` encyclopedia.

## At a Glance: Inputs → Steps → Outputs & Safety Stops

- **Inputs:** Markdown articles from `wikip-co/content` (via `CONTENT_REPO_ROOT`, sibling `../content`, or managed `.build/content-repo`), `site-content-excludes.txt`, and Hexo configuration/themes under `site/`.
- **Steps:** Run `unittest` suite → mirror filtered Markdown via `scripts/prepare-content` (single-pass `git log` mtime restore) → `npm ci` + `hexo clean` + `hexo generate` → publish `public/` to `wikip-co/public` and (when output changed or site files pushed) build/push Node 20 Docker image.
- **Outputs:** Static HTML in ignored `public/` (synced to `wikip-co/public` for Cloudflare Pages) and multi-arch `anthonyrussano/wikip.co` container image.
- **Safety stops:**
  - Refuses to overwrite a nested Git checkout at `site/source/_posts/.git` or `public/.git`, or a dirty managed `.build/content-repo`.
  - Excludes `.github/`, `.github/**`, `.gitignore`, and `Natural Healing/STYLE-GUIDE.md` via `site-content-excludes.txt` so repo metadata never publishes as posts.
  - Upstream `wiki-research-publisher` only opens draft PRs in `wikip-co/content`; this site builds only from merged `content/main` (or explicit local checkouts).

## Repository Separation

| Repository | Responsibility |
| --- | --- |
| `wikip-co/content` | Markdown source of truth (human-reviewed merges trigger site builds) |
| `wikip-co/wikip.co` | Hexo config, wiki theme EJS templates, `scripts/prepare-content`, `scripts/build-site`, Node 20 `Dockerfile`, tests, and CI |
| `wikip-co/public` | Generated HTML published to Cloudflare Pages |

No Git submodules are used. `site/source/_posts` and `public` are gitignored build directories.

## Key Implementation Details

- **Single-pass timestamp restore (`scripts/prepare-content`):** Runs one `git log --format='COMMIT %ct' --name-only -- '*.md'` pass (~6 ms across 3,207 Markdown files) to restore commit mtimes on clean tracked files while preserving working-tree and staged edit mtimes for Hexo cache invalidation.
- **Strict content exclusions (`site-content-excludes.txt`):** Strips `.github/`, `.github/**`, `.gitignore`, and `Natural Healing/STYLE-GUIDE.md` during `rsync --delete --delete-excluded`.
- **Clean wiki theme templates (`site/themes/wiki/layout/common/article.ejs`):**
  - Edit, History, Source, and New links strip the leading `_posts/` prefix so `/edit/`, `/commits/`, `/blob/`, and `/new/` URLs resolve directly against `wikip-co/content`.
  - Removed the broken `<h1>` `/rss2.xml` (`myFunction3`) click handler and removed the unused 0-byte `site/themes/wiki/source/functions/api/submit.js`.
- **Modernized container (`Dockerfile`):** Uses `node:20-alpine`, `npm ci`, and `NODE_OPTIONS=--max-old-space-size=4096`, exposing port `4000` (`npx hexo generate && exec npx hexo server`).

## Local Build & Verification

Run the offline unit and template regression suite first:

```bash
python3 -m unittest discover -s tests
```

Build locally with `content` and `wikip.co` checked out as siblings:

```bash
./scripts/build-site
```

Override the content source or revision when needed:

```bash
# Use an explicit local content checkout
CONTENT_REPO_ROOT=/path/to/content ./scripts/build-site

# Build a specific ref via the managed .build/content-repo checkout
CONTENT_REF=main ./scripts/prepare-content
```

## CI Deployment (`.github/workflows/generator.yml`)

1. Triggered by `repository_dispatch` (`content-updated` with exact `content_sha` from `wikip-co/content`), `workflow_dispatch`, or pushes to `main` touching `site/**`, `scripts/**`, `tests/**`, `Dockerfile`, `site-content-excludes.txt`, or the workflow itself.
2. Runs `python3 -m unittest discover -s tests` before checking out content or building.
3. Checks out `wikip-co/content` at the dispatched `content_sha` (or `main`) and `wikip-co/public` into `.build/`.
4. Runs `./scripts/prepare-content`, `npm ci --prefix site`, `hexo clean`, and `hexo build` on Node 20.
5. Syncs `public/` into `.build/public-repo/`, logs `content_sha`, and commits/pushes only when `git diff --cached` is non-empty (`workflow publish: content <sha> (site <sha>)`).
6. Builds and pushes the multi-arch (`linux/amd64,linux/arm64`) Docker image **only when public output changed or the trigger was a `push` event** (no-op dispatch runs skip Docker cleanly).

## Live URLs & Docker

- https://wikip.co/ · https://www.wikip.co/ · https://public-kb6.pages.dev/
- https://ipfs.wikip.co/ · https://wikip.on.fleek.co/
- Docker image: `anthonyrussano/wikip.co` (`docker run -p 4000:4000 anthonyrussano/wikip.co`)
- Cross-repository publishing architecture and runbooks live in the [Research handbook](https://wikip-co.github.io/wikip-research-project/).
