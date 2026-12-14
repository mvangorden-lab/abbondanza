# 🍝 Abbondanza — La Cucina di Famiglia

> *"Mangia bene, ridi spesso, ama molto."*

**Abbondanza** preserves and shares a family's collection of Italian-American recipes — scanned from handwritten cards, transcribed by AI, and served in a beautiful web cookbook with a built-in AI cooking assistant, Nonna Forno 👵.

## ✨ Features

- **📖 Family Recipe Browser** — Browse 180+ authentic Italian-American recipes with search, category filters, and expandable recipe cards
- **🖼️ Original Scan Viewer** — Every recipe includes photos of the original handwritten cards
- **🤖 Nonna Forno AI Chat** — Ask about recipes, ingredients, substitutions, or cooking techniques
- **👨‍👩‍👧‍👧 Family Accounts** — Multiple family member profiles with role-based access
- **🔒 Secure Auth** — bcrypt passwords, session cookies, rate limiting
- **🌐 Self-Hosted** — Simple Express.js app, deploy anywhere

## 🚀 Quick Start

```bash
# Clone the repo
git clone https://github.com/mvangorden-lab/abbondanza.git
cd abbondanza/website

# Install dependencies
npm install

# Start the server (mock chat mode — no AI backend needed)
MOCK_CHAT=true node server.js
```

Open **http://localhost:3087** and log in with:

| Username | Password | Role |
|----------|----------|------|
| `famiglia` | `abbondanza2024` | Admin |
| `nonna` | `cucina` | Admin |

*(Change these passwords before deploying!)*

## 📋 Prerequisites

- **Node.js 18+** (tested with Node 22+)
- **npm** (comes with Node.js)

### Optional: Nonna Forno AI Backend

The AI chat feature works out of the box in **mock mode** (`MOCK_CHAT=true`), which returns helpful cooking advice without any external service.

For the full AI experience, connect the app to an [OpenClaw](https://openclaw.ai) gateway with the Forno agent configured:

```bash
# Point to your OpenClaw gateway
OPENCLAW_BIN=/path/to/openclaw \
OPENCLAW_AGENT=forno \
node server.js
```

## 🗂️ Project Structure

```
abbondanza/
├── README.md              ← You are here
├── LICENSE
├── PROJECT.md             ← Agent project context
├── .gitignore
├── images/                ← Full-resolution recipe scans (223 images)
├── images-sm/             ← Smaller web-optimized versions (219 images)
├── ocr/                   ← OCR transcription output (JSON per image)
├── website/               ← The web application
│   ├── server.js          ← Express.js server
│   ├── index.html         ← Login page
│   ├── app.html           ← Cookbook + chat interface
│   ├── style.css          ← Italian-themed styles
│   ├── auth.js            ← Login/logout client logic
│   ├── chat.js            ← Recipe browser and chat UI
│   ├── data/
│   │   ├── recipes.json   ← 183 curated recipes (ingredients, instructions, images)
│   │   └── users.json     ← Family member accounts (bcrypt hashed)
│   └── recipe-images → ../images-sm  ← Symlinked image serving
├── assets/
├── forno-agent/           ← Nonna Forno AI agent persona
└── print-layout/          ← Printable cookbook layouts
```

## ⚙️ Configuration

All configuration is through environment variables:

| Variable | Default | Description |
|----------|---------|-------------|
| `PORT` | `3087` | Server port |
| `HOST` | `0.0.0.0` | Bind address |
| `SESSION_SECRET` | `replace-this-secret-before-production` | Cookie signing key |
| `MOCK_CHAT` | `false` | Use mock AI responses (no backend needed) |
| `OPENCLAW_BIN` | `openclaw` | Path to OpenClaw CLI |
| `OPENCLAW_AGENT` | `forno` | OpenClaw agent name for AI chat |
| `RECIPES_PATH` | `data/recipes.json` | Custom recipes JSON path |
| `HTTPS_KEY_PATH` | — | Enable HTTPS: path to SSL key |
| `HTTPS_CERT_PATH` | — | Enable HTTPS: path to SSL cert |
| `RATE_LIMIT_MAX` | `10` | Max chat requests per minute |

## 📖 Environment Variables Quick Reference

```bash
# Development (mock chat, no HTTPS)
PORT=3087 MOCK_CHAT=true node server.js

# Production (with HTTPS and OpenClaw AI)
HTTPS_KEY_PATH=/etc/ssl/private/key.pem \
HTTPS_CERT_PATH=/etc/ssl/certs/cert.pem \
SESSION_SECRET=$(openssl rand -hex 32) \
node server.js
```

## 🔧 Admin Features

Logged in as `famiglia` or `nonna` (admin users), you can manage family accounts:

- **`GET /api/users`** — List all users (no passwords)
- **`POST /api/users`** — Add a new family member

```bash
# Example: add a new user
curl -X POST http://localhost:3087/api/users \
  -H "Content-Type: application/json" \
  -d '{"username":"mario","password":"secret123","displayName":"Mario","role":"family"}' \
  --cookie "forno_session=<your-session-cookie>"
```

## 📜 License

The **code** in this project is licensed under the MIT License — see [LICENSE](LICENSE).

The **recipe content** (text, images, transcriptions) is family material shared for personal, non-commercial use. If you'd like to feature these recipes elsewhere, please reach out.

## 🧑‍🍳 About the Recipes

These recipes were scanned from handwritten family recipe cards in November 2024. They represent generations of Italian-American cooking — cookies, cakes, breads, pastries, pasta, and more — each with its own story.

The OCR transcription was done using AI, then curated into structured recipe data with parsed ingredients, instructions, and Nonna's original notes preserved in all their charming character.

## 🙏 Credits

- **Recipe scans & curation** — La Famiglia Abbondanza ❤️
- **Built with** — [Express.js](https://expressjs.com/), [bcrypt](https://github.com/kelektiv/node.bcrypt.js)
- **AI transcription** — Google Gemini API
- **Nonna Forno** — An [OpenClaw](https://openclaw.ai) agent persona

---

*"In cucina non si butta via niente." — Nonna*
