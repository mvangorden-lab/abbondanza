# 🍝 Family Cookbook — Nonna's Kitchen

> *"Mangia bene, ridi spesso, ama molto."*

A web app to preserve and share your family's recipes. Browse recipes, view scanned cards, and chat with Nonna about cooking — all in a beautiful, self-hosted cookbook.

## ✨ Features

- **📖 Recipe Browser** — Browse, search, and filter recipes by category
- **🖼️ Recipe Images** — Upload and view photos of original handwritten cards
- **🤖 Nonna AI Chat** — Ask about recipes, ingredients, substitutions, or cooking techniques (works in mock mode or with an AI backend)
- **🔧 Recipe Management** — Import your family recipes from a JSON file, add them individually, or delete them
- **👨‍👩‍👧‍👧 Family Accounts** — Role-based access with admin capabilities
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

> ⚠️ **Change these passwords before deploying!** Generate new bcrypt hashes and update `data/users.json`.

### Import Your Family Recipes

1. Log in as an admin user (famiglia or nonna)
2. Click the **Admin** button in the top bar
3. Go to the **Import** tab
4. Drag and drop (or browse for) a JSON file with your recipes

The JSON format should be an array of recipe objects:

```json
[
  {
    "title": "Grandma's Cookies",
    "category": "cookies",
    "description": "A family favorite...",
    "servings": "24 cookies",
    "prep_time": "15 minutes",
    "cook_time": "10 minutes",
    "ingredients": ["2 cups flour", "1 cup sugar"],
    "instructions": ["Preheat oven to 350°F", "Mix ingredients..."],
    "nonna_notes": "Secret: add a pinch of cinnamon"
  }
]
```

> 💡 **Tip:** Upload a photo of each recipe card by clicking the **📋** button next to a recipe in the Admin panel, then use the image upload feature (coming soon).

## 📋 Prerequisites

- **Node.js 18+** (tested with Node 22+)
- **npm**

### Optional: Nonna AI Backend

The AI chat works in **mock mode** (`MOCK_CHAT=true`) out of the box with cooking-themed responses. For the full AI experience, connect to an [OpenClaw](https://openclaw.ai) gateway:

```bash
OPENCLAW_BIN=/path/to/openclaw \
OPENCLAW_AGENT=forno \
node server.js
```

## 🗂️ Project Structure

```
├── README.md
├── LICENSE
├── .gitignore
├── website/               ← The web application
│   ├── server.js          ← Express.js server with recipe management API
│   ├── index.html         ← Login page
│   ├── app.html           ← Cookbook + chat + admin interface
│   ├── style.css          ← Italian-themed styles
│   ├── auth.js            ← Login/logout client logic
│   ├── chat.js            ← Recipe browser and chat UI
│   ├── admin.js           ← Admin recipe management panel
│   ├── data/
│   │   ├── recipes.json   ← Your family's recipes (import yours!)
│   │   └── users.json     ← Account configuration (bcrypt hashed)
│   └── uploads/           ← Uploaded recipe images
└── forno-agent/           ← Nonna AI agent persona
```

## ⚙️ Configuration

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

## 🔧 Admin Features

Admin users see an **Admin** button in the top bar. From there you can:

- **Import** — Upload a JSON file of recipes (replace or merge)
- **Recipes** — View all recipes with search and delete
- **Add Recipe** — Add a single recipe through a form
- **Export** — Download individual recipes as JSON files

## 📜 License

The **code** in this project is licensed under the MIT License — see [LICENSE](LICENSE). The recipe content you add is yours.

## 🙏 Credits

- Built with [Express.js](https://expressjs.com/) and [bcrypt](https://github.com/kelektiv/node.bcrypt.js)
- Nonna AI agent built on [OpenClaw](https://openclaw.ai)

---

*"In cucina non si butta via niente." — Nonna*
