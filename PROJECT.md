# abbondanza

## Purpose
Abbondanza family recipe / estate archive project. The recipe image corpus is core source material and must be kept in this repo so future agents can rebuild OCR, layouts, and app/search features from the original scans.

## Repo rule
This project is stored as its own git repo for agent-shared context. Agents should read this file first, then README/docs/source as needed.

## Source Assets
- `images/` — primary recipe/archive JPG images. Commit these.
- `images-sm/` — smaller derivative JPGs used for lighter browsing/OCR/layout workflows. Commit these too.
- Raw HEICs, PDFs, generated print output, logs, caches, dependencies, secrets, and runtime media dumps stay ignored unless Marcus explicitly promotes them.

## Notes
- Do not commit secrets, generated builds, dependency folders, logs, or runtime media dumps.
- Recipe JPG/PNG assets are an intentional exception to the general media-dump rule because they are the project’s source data.
- Use commits as safe checkpoints after meaningful changes.
