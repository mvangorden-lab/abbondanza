# PROJECT-STATUS.md -- Abbondanza Forno Scaffold

## What's been scaffolded

### Forno agent
Created under `/home/marcus/.openclaw/agents/forno/`:
- `agent/agent.md` -- Nonna Forno core persona and operating scope
- `agent/MEMORY.md` -- three-tier isolated memory plan
- `agent/IDENTITY.md` -- agent identity
- `agent/SAFEGUARDS.md` -- topic, isolation, and cost/model rules
- `SOUL.md` -- full persona guide
- `openclaw.json` -- model and tool allowlist
- `memory/permanent/cookbook-index.md` -- placeholder
- `memory/permanent/italian-cooking-notes.md` -- placeholder
- `memory/users/.gitkeep`
- `memory/session/.gitkeep`

### Website scaffold
Created under `/home/marcus/.openclaw/workspace/projects/abbondanza/website/`:
- `index.html` -- family login page
- `app.html` -- cookbook + chat interface
- `style.css` -- Italian recipe card styling
- `auth.js` -- login/logout/session guard behavior
- `chat.js` -- recipe loading and chat UI
- `server.js` -- Express server with login, chat, recipes, static serving, and optional HTTPS
- `data/recipes.json` -- empty placeholder array

## Waiting on Phase 1 OCR output
The following are placeholders until OCR/import work is completed:
- `memory/permanent/cookbook-index.md`
- `memory/permanent/italian-cooking-notes.md`
- `website/data/recipes.json`
- Rich recipe search, page references, ingredient tagging, and reconstructed family notes

## Login accounts currently configured
These are hardcoded in `server.js` as bcrypt hashes:
- `famiglia` / `abbondanza2024`
- `nonna` / `cucina`

To change them:
1. Generate new bcrypt hashes
2. Replace the values in the `USERS` object in `server.js`
3. Restart the server

## How to run locally
From the website directory:

```bash
cd /home/marcus/.openclaw/workspace/projects/abbondanza/website
npm install express bcrypt
node server.js
```

Then open:
- `http://localhost:3087`

Optional environment variables:
- `PORT` -- server port
- `HOST` -- bind host
- `SESSION_SECRET` -- replace default secret before any real deployment
- `RECIPES_PATH` -- alternate cookbook JSON path
- `OPENCLAW_CHAT_URL` -- upstream endpoint for Forno agent chat
- `OPENCLAW_AGENT` -- agent identifier, default `forno`
- `HTTPS_KEY_PATH` and `HTTPS_CERT_PATH` -- enable HTTPS if both are set

## Notes
- The chat endpoint assumes an upstream OpenClaw-compatible API at `/api/chat`; wiring may need adjustment depending on the final agent runtime surface.
- Sessions are currently in-memory, suitable for local scaffold/dev only.
- A production deployment should replace the default session secret and likely move sessions to persistent storage.
