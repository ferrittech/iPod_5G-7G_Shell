# Ferrit Tech website v16 — automatic project publishing

## What changed

- Added a GitHub Actions build and deploy workflow for GitHub Pages.
- Added a repository discovery script that lists every public repository owned by `ferrittech`, excluding the website repository itself.
- Added static HTML generation for each eligible project at `/projects/<repository-slug>/`.
- Added automatic project cards to both existing homepage project collections.
- Added automatic project discovery data (`projects.json`) for the existing guide viewer.
- Added per-project title, description, canonical URL, Open Graph metadata and `CreativeWork` structured data.
- Added safe Markdown rendering with raw HTML disabled and sanitization applied.
- Added relative image/link resolution, automatic image cover selection and an additional gallery for unreferenced repository images.
- Added automatic download lists for common 3D printing, CAD, document and archive file types.
- Added automatic XML sitemap generation and preserved the existing robots.txt behaviour.
- Preserved the Google Search Console verification file exactly as it exists in the live repository.
- Added automated unit and end-to-end fixture tests.

## Compatibility

- Existing homepage content, visual identity, fonts, navigation, animations and project guide viewer are retained.
- Existing `projects.txt` remains only as a compatibility fallback. It is no longer the normal source of the project list.
- Existing project repositories remain the source of truth for their README, photos and downloads.

## Deployment requirement

GitHub Pages must use **Settings → Pages → Build and deployment → Source → GitHub Actions** for the included deployment workflow to publish the generated `dist/` artifact.
