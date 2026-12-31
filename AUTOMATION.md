# Ferrit Tech project publishing

The website now builds its project catalogue from **all public repositories owned by `ferrittech`**. The website repository (`ferrittech.github.io`) is excluded. A repository is published when it has a non-empty README at its root. There is no longer a need to edit `projects.txt` or the website HTML/CSS to add a project.

## Normal workflow

1. Create a public repository under the `ferrittech` GitHub account.
2. Add a root `README.md` with a project title and useful description.
3. Add images and files to that repository and reference images in Markdown using relative paths, for example `![Finished part](images/main.jpg)`.
4. Commit and push. The website workflow checks for new repositories hourly and rebuilds the site. GitHub can delay scheduled workflows during high load, so publication is automatic but not guaranteed to be instantaneous. You can also run **Actions → Build and deploy Ferrit Tech → Run workflow** in the website repository to publish immediately.

The generator creates `/projects/<repository-name>/` pages, adds them to both project lists, and regenerates `projects.json` and `sitemap.xml`. It renders README Markdown into static HTML so the project content is present in the page source for search engines. Existing project files remain hosted in their source repositories; the website links to them rather than duplicating large downloads.

## Optional README metadata

A YAML block at the very top of a README is optional:

```yaml
---
title: iPod Classic Battery Bracket
description: Custom 3D-printed battery mounting bracket.
category: Components
cover: images/main.jpg
order: 10
---
```

Supported fields:

- `title`: display title. Defaults to the first Markdown H1, then the repository name.
- `description`: search description and project-card summary. Defaults to the GitHub repository description or first paragraph.
- `category`: small project category label. Defaults to `Project`.
- `cover`: path to the cover image, relative to the repository root.
- `order`: optional numeric ordering value. Lower numbers appear first; the iPod shell stays first to preserve the existing guide behaviour.
- `exclude: true` or `website: false`: opt a public repository out of the website.

## README content and downloads

Standard Markdown headings, paragraphs, lists, tables, blockquotes, links, images and fenced code blocks are supported. Relative Markdown image paths are converted to raw GitHub image URLs. Relative links point to their files in the source repository. Files with common 3D/CAD/document/archive extensions are automatically listed in a Downloads section.

The source repository remains the source of truth. Update its README, images or files and the next site rebuild reflects the changes. Images referenced in the README are rendered in the project article. Unreferenced images in the repository are automatically discovered and shown in a supplementary gallery (up to 18 images). The first suitable image is also used as the card/hero cover when no cover is specified. The website CSS/template is shared, so adding a repository does not require changing the website design.

## GitHub Pages setup (one-time)

After uploading this version, open the website repository's **Settings → Pages → Build and deployment → Source** and select **GitHub Actions**. The included workflow then builds and deploys the site on pushes, manual runs and hourly repository discovery. Do not delete the Google Search Console verification file.

## Important behaviour and limitations

- Only public repositories owned by the `ferrittech` account are considered. Private repositories are never published.
- The website repository itself is excluded. Repositories without a root README or with an empty README are skipped.
- New repositories and README/file changes are discovered by the hourly poll. Scheduled workflow timing is controlled by GitHub and can be delayed; use the manual workflow run for immediate publishing.
- If the GitHub API is unavailable or rate-limited, the build fails and the previous published site remains in place rather than deploying an incomplete catalogue.
- The workflow uses the public GitHub API without a personal access token. Do not add a personal access token or other secret for this workflow.
- A public repository's contents become public on Ferrit Tech as well. Do not put private, licensed, or confidential material in a repository intended for automatic publication.
- GitHub Actions scheduled workflows can be disabled by GitHub after 60 days without repository activity. If that happens, re-enable the workflow in the Actions tab or run it manually.
