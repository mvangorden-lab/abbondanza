# Family Cookbook (formerly Abbondanza)

## Purpose
Generic family cookbook web app with recipe management and Nonna AI chat. This is the public/anonymized version — family-specific recipe data lives locally only.

## Repo rule
The project files and website code are in git. Family recipe data (images, OCR, populated recipes) is kept local via .gitignore.

## Key Directories
- `website/` — Express.js web app with login, recipe browser, AI chat, and admin recipe management
- `forno-agent/` — Nonna AI agent persona (local OpenClaw integration)
- `images/`, `images-sm/`, `ocr/` — Local-only family recipe data (not tracked in git)

## Notes
- Use `MOCK_CHAT=true` for standalone operation without AI backend
- Import family recipes via the Admin panel (JSON file upload)
- Family recipe data (images, OCR, populated JSON) stays local — see .gitignore
