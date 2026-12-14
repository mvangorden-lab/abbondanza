const fs = require('fs');
const path = require('path');
const https = require('https');
const http = require('http');
const crypto = require('crypto');
const { execFile } = require('child_process');
const express = require('express');
const bcrypt = require('bcrypt');

const app = express();
const PORT = Number(process.env.PORT || 3087);
const HOST = process.env.HOST || '0.0.0.0';
const SESSION_COOKIE = 'forno_session';
const SESSION_SECRET = process.env.SESSION_SECRET || 'replace-this-secret-before-production';
const RECIPES_PATH = process.env.RECIPES_PATH || path.join(__dirname, 'data', 'recipes.json');
const OPENCLAW_CHAT_URL = process.env.OPENCLAW_CHAT_URL || 'http://127.0.0.1:3000/api/chat';
const OPENCLAW_AGENT = process.env.OPENCLAW_AGENT || 'forno';
const OPENCLAW_BIN = process.env.OPENCLAW_BIN || '/home/marcus/.npm-global/bin/openclaw';
const CHAT_TIMEOUT_MS = 95_000;
const THINKING_WARNING_MS = 60_000;
const RATE_LIMIT_WINDOW_MS = 60_000;
const RATE_LIMIT_MAX = 10;
const MOCK_CHAT = process.env.MOCK_CHAT === 'true';
const USE_HTTPS = !!(process.env.HTTPS_KEY_PATH && process.env.HTTPS_CERT_PATH);

const USERS_PATH = path.join(__dirname, 'data', 'users.json');

function loadUsers() {
  try {
    return JSON.parse(fs.readFileSync(USERS_PATH, 'utf8'));
  } catch {
    return {};
  }
}

function getUser(username) {
  const users = loadUsers();
  return users[username] || null;
}

const sessions = new Map();
const requestBuckets = new Map();

app.use(express.json());

// Serve uploaded recipe images
const UPLOADS_DIR = path.join(__dirname, 'uploads');
if (!fs.existsSync(UPLOADS_DIR)) {
  fs.mkdirSync(UPLOADS_DIR, { recursive: true });
}
app.use('/uploads', express.static(UPLOADS_DIR, { maxAge: '7d', immutable: true }));
// Legacy recipe images path (local family data, may be absent)
app.use('/recipe-images', express.static(path.join(__dirname, 'recipe-images'), {
  maxAge: '7d',
  immutable: true
}));

// Serve other static files with short cache for dev
app.use(express.static(__dirname, {
  index: ['index.html', 'app.html'],
  maxAge: 0,
  etag: false
}));

function sign(value) {
  return crypto.createHmac('sha256', SESSION_SECRET).update(value).digest('hex');
}

function createCookie(username) {
  const token = crypto.randomBytes(24).toString('hex');
  const sessionId = `${username}.${token}`;
  sessions.set(sessionId, { username, createdAt: Date.now() });
  return `${sessionId}.${sign(sessionId)}`;
}

function parseCookies(req) {
  const header = req.headers.cookie || '';
  return Object.fromEntries(
    header.split(';').map((part) => part.trim()).filter(Boolean).map((part) => {
      const index = part.indexOf('=');
      return [part.slice(0, index), decodeURIComponent(part.slice(index + 1))];
    })
  );
}

function getSession(req) {
  const cookies = parseCookies(req);
  const raw = cookies[SESSION_COOKIE];
  if (!raw) return null;

  const lastDot = raw.lastIndexOf('.');
  if (lastDot === -1) return null;

  const sessionId = raw.slice(0, lastDot);
  const signature = raw.slice(lastDot + 1);
  if (sign(sessionId) !== signature) return null;

  return sessions.get(sessionId) ? { id: sessionId, ...sessions.get(sessionId) } : null;
}

function requireSession(req, res, next) {
  const session = getSession(req);
  if (!session) {
    return res.status(401).json({ error: 'Not authenticated' });
  }
  req.session = session;
  next();
}

function enforceChatRateLimit(req, res, next) {
  const key = req.session?.id || req.ip || 'anonymous';
  const now = Date.now();
  const bucket = requestBuckets.get(key) || [];
  const recent = bucket.filter((ts) => now - ts < RATE_LIMIT_WINDOW_MS);

  if (recent.length >= RATE_LIMIT_MAX) {
    return res.status(429).json({ error: 'Too many chat requests. Try again in a minute.' });
  }

  recent.push(now);
  requestBuckets.set(key, recent);
  next();
}

function generateMockReply(message) {
  const msg = message.toLowerCase();
  const recipes = JSON.parse(fs.readFileSync(RECIPES_PATH, 'utf8'));
  const titles = recipes.filter(r => !r.is_blank).map(r => r.title).filter(Boolean);

  if (msg.includes('hello') || msg.includes('ciao') || msg.includes('hi')) {
    return 'Ciao, caro! Welcome to Nonna\'s kitchen. Ask me about any recipe, ingredient, or technique. Mangia bene, ridi spesso!';
  }
  if (msg.includes('thank') || msg.includes('grazie')) {
    return 'Prego, my dear! Cooking is love made visible. Come back anytime!';
  }
  if (msg.includes('recipe') || msg.includes('cook') || msg.includes('make') || msg.includes('bake') || msg.includes('how')) {
    const randomRecipe = titles[Math.floor(Math.random() * titles.length)];
    return `Ah, you want to cook! Let me tell you about ${randomRecipe} — it\'s a family favorite. The secret is always patience and good ingredients. Check the cookbook on the left for the full recipe, and remember: in cucina non si butta via niente!`;
  }
  if (msg.includes('ingredient') || msg.includes('substitut')) {
    return 'In the old country, we used what we had. No buttermilk? Add a spoonful of vinegar to milk. No eggs? Mashed banana works in a pinch. No wine? Then send Nonna to the store, because that\'s a real emergency!';
  }
  if (msg.includes('nonna') || msg.includes('cooki') || msg.includes('dessert') || msg.includes('cake')) {
    return 'Dolci! Dolci! We have so many wonderful cookies and cakes in the cookbook — Pineapple Cookies, Cannoli, Amaretti, Zeppoli... Each one has a story. Look through the recipes on the left and let me know which one catches your eye!';
  }
  if (msg.includes('pasta') || msg.includes('sauce') || msg.includes('dinner') || msg.includes('chicken')) {
    return 'For a proper Italian dinner, start with something from the cookbook. I see we have Chicken Sorrento, Fettuccine Alfredo, and Arancini di riso. The secret to a good sauce? Low and slow, like Nonna says: "Piano, piano — si arriva lontano."';
  }

  const randomRecipe = titles[Math.floor(Math.random() * titles.length)];
  return `Mamma mia, what a question! You know what reminds me of? ${randomRecipe}. It\'s one of those recipes that takes me right back to the old kitchen. Check the cookbook, ask me more — I could talk about food all day!`;
}

async function invokeFornoAgent(message, username, displayName) {
  if (MOCK_CHAT) {
    return generateMockReply(message);
  }
  const sessionId = `forno-web-${username}`;
  const args = [
    'agent',
    '--agent', OPENCLAW_AGENT,
    '--session-id', sessionId,
    '--message', message,
    '--timeout', '90',
    '--json'
  ];

  return new Promise((resolve, reject) => {
    const timer = setTimeout(() => reject(new Error('Forno is thinking... please try again in a moment')), THINKING_WARNING_MS);
    execFile(OPENCLAW_BIN, args,
      {
        timeout: CHAT_TIMEOUT_MS,
        maxBuffer: 1024 * 1024 * 4,
        env: { ...process.env, PATH: process.env.PATH || '' }
      },
      (err, stdout, stderr) => {
        clearTimeout(timer);
        if (err) {
          if (err.code === 'ENOENT') {
            return reject(new Error(`openclaw CLI not found at ${OPENCLAW_BIN}`));
          }
          if (err.killed || err.signal === 'SIGTERM') {
            return reject(new Error('Forno is thinking... please try again in a moment'));
          }
          return reject(new Error((stderr || err.message || 'Unknown OpenClaw error').trim()));
        }

        const output = stdout.trim();
        if (!output) {
          return reject(new Error('OpenClaw returned an empty response'));
        }

        try {
          const parsed = JSON.parse(output);
          const text = parsed.result?.payloads?.[0]?.text
            || parsed.reply
            || parsed.message
            || parsed.output
            || parsed.text
            || parsed.result?.finalAssistantVisibleText
            || output;
          resolve(text);
        } catch {
          resolve(output || 'Mangia mangia!');
        }
      }
    );
  });
}

app.post('/api/login', async (req, res) => {
  const { username, password } = req.body || {};
  const user = getUser(username);
  if (!user || typeof password !== 'string') {
    return res.status(401).json({ error: 'Invalid username or password' });
  }

  const ok = await bcrypt.compare(password, user.hash);
  if (!ok) {
    return res.status(401).json({ error: 'Invalid username or password' });
  }

  const signedSession = createCookie(username);
  sessions.set(signedSession.slice(0, signedSession.lastIndexOf('.')), {
    username,
    displayName: user.display_name || username,
    role: user.role || 'family',
    createdAt: Date.now()
  });
  const secureFlag = USE_HTTPS ? '; Secure' : '';
  res.setHeader('Set-Cookie', `${SESSION_COOKIE}=${signedSession}; HttpOnly; Path=/; SameSite=Lax${secureFlag}`);
  res.json({ ok: true, username, displayName: user.display_name || username });
});

app.post('/api/logout', (req, res) => {
  const session = getSession(req);
  if (session) {
    sessions.delete(session.id);
  }
  const secureFlag = USE_HTTPS ? '; Secure' : '';
  res.setHeader('Set-Cookie', `${SESSION_COOKIE}=; HttpOnly; Path=/; Max-Age=0; SameSite=Lax${secureFlag}`);
  res.json({ ok: true });
});

app.get('/api/health', (req, res) => {
  res.json({ status: 'ok', agent: OPENCLAW_AGENT });
});

app.get('/api/session', requireSession, (req, res) => {
  res.json({ ok: true, username: req.session.username, displayName: req.session.displayName || req.session.username });
});

app.get('/api/recipes', requireSession, async (req, res) => {
  try {
    const raw = await fs.promises.readFile(RECIPES_PATH, 'utf8');
    const recipes = JSON.parse(raw);
    res.json({ recipes: Array.isArray(recipes) ? recipes : [] });
  } catch (error) {
    if (error.code === 'ENOENT') {
      return res.json({ recipes: [] });
    }
    res.status(500).json({ error: 'Could not read recipes' });
  }
});

app.post('/api/chat', requireSession, enforceChatRateLimit, async (req, res) => {
  const message = String(req.body?.message || '').trim();
  const username = req.session?.username || 'guest';
  if (!message) {
    return res.status(400).json({ error: 'Message is required' });
  }

  try {
    const displayName = req.session?.displayName || username;
    const reply = await invokeFornoAgent(message, username, displayName);
    res.json({ reply });
  } catch (error) {
    console.error('[forno-chat]', error.message);
    // Fall back to mock chat when OpenClaw isn't available
    if (!MOCK_CHAT && /ENOENT|openclaw CLI not found/i.test(error.message)) {
      const fallbackReply = generateMockReply(message);
      console.log('[forno-chat] Falling back to mock chat response');
      return res.json({ reply: `👵 (Nonna is in mock mode — OpenClaw not connected)\n\n${fallbackReply}` });
    }
    const status = /timed out/i.test(error.message) ? 504 : 502;
    res.status(status).json({ error: `Forno è occupata: ${error.message}` });
  }
});

// Admin: list users (no passwords)
app.get('/api/users', requireSession, (req, res) => {
  if (req.session.role !== 'admin') return res.status(403).json({ error: 'Admin only' });
  const users = loadUsers();
  const list = Object.entries(users).map(([k, v]) => ({
    username: k, displayName: v.display_name, role: v.role
  }));
  res.json({ users: list });
});

// Admin: add user
app.post('/api/users', requireSession, async (req, res) => {
  if (req.session.role !== 'admin') return res.status(403).json({ error: 'Admin only' });
  const { username, password, displayName, role } = req.body || {};
  if (!username || !password) return res.status(400).json({ error: 'username and password required' });

  const users = loadUsers();
  if (users[username]) return res.status(409).json({ error: 'User already exists' });

  const hash = await bcrypt.hash(password, 12);
  users[username] = { hash, display_name: displayName || username, role: role || 'family' };
  fs.writeFileSync(USERS_PATH, JSON.stringify(users, null, 2));

  // Create Forno memory dir for new user
  const memDir = path.join('/home/marcus/.openclaw/agents/forno/memory/users', username);
  if (!fs.existsSync(memDir)) {
    fs.mkdirSync(memDir, { recursive: true });
    fs.writeFileSync(path.join(memDir, 'profile.md'),
      `# ${displayName || username} \u2014 Kitchen Profile\n\n## Preferences\n- (Forno will learn)\n\n## Favorite Recipes\n- (tracked)\n\n## Cooking Notes\n- (remembered)\n`);
  }

  res.json({ ok: true, username, displayName: displayName || username });
});

// Helper: read/write recipes
function loadRecipes() {
  try {
    const raw = fs.readFileSync(RECIPES_PATH, 'utf8');
    const parsed = JSON.parse(raw);
    return Array.isArray(parsed) ? parsed : [];
  } catch {
    return [];
  }
}

function saveRecipes(recipes) {
  fs.writeFileSync(RECIPES_PATH, JSON.stringify(recipes, null, 2));
}

function nextRecipeId(recipes) {
  let max = 0;
  for (const r of recipes) {
    const num = parseInt((r.id || '').replace(/^r/, ''), 10);
    if (num > max) max = num;
  }
  return `r${String(max + 1).padStart(3, '0')}`;
}

// Admin: Import recipes from JSON file
app.post('/api/recipes/import', requireSession, async (req, res) => {
  if (req.session.role !== 'admin') return res.status(403).json({ error: 'Admin only' });
  const { recipes, mode } = req.body || {};
  if (!Array.isArray(recipes)) return res.status(400).json({ error: 'recipes must be an array' });

  let existing = loadRecipes();
  let updated = mode === 'merge' ? [...existing, ...recipes] : recipes;

  updated = updated.map((r, i) => {
    if (!r.id) r.id = `r${String(i + 1).padStart(3, '0')}`;
    if (!r.images) r.images = [];
    return r;
  });

  saveRecipes(updated);
  console.log('Imported ' + updated.length + ' recipes (mode: ' + (mode || 'replace') + ')');
  res.json({ ok: true, count: updated.length });
});

// Admin: Add single recipe
app.post('/api/recipes', requireSession, async (req, res) => {
  if (req.session.role !== 'admin') return res.status(403).json({ error: 'Admin only' });
  const recipe = req.body;
  if (!recipe || !recipe.title) return res.status(400).json({ error: 'Recipe title is required' });

  let existing = loadRecipes();
  recipe.id = nextRecipeId(existing);
  recipe.images = recipe.images || [];
  existing.push(recipe);
  saveRecipes(existing);
  res.json({ ok: true, recipe });
});

// Admin: Delete recipe
app.delete('/api/recipes/:id', requireSession, async (req, res) => {
  if (req.session.role !== 'admin') return res.status(403).json({ error: 'Admin only' });
  const { id } = req.params;
  let existing = loadRecipes();
  const filtered = existing.filter(r => r.id !== id);
  if (filtered.length === existing.length) return res.status(404).json({ error: 'Recipe not found' });
  saveRecipes(filtered);
  res.json({ ok: true });
});

app.get('/{*path}', (req, res, next) => {
  if (req.path.startsWith('/api/')) return next();
  if (req.path === '/' || req.path === '/index.html') {
    return res.sendFile(path.join(__dirname, 'index.html'));
  }
  if (req.path === '/app' || req.path === '/app.html') {
    return res.sendFile(path.join(__dirname, 'app.html'));
  }
  const candidate = path.join(__dirname, req.path.replace(/^\//, ''));
  if (candidate.startsWith(__dirname) && fs.existsSync(candidate) && fs.statSync(candidate).isFile()) {
    return res.sendFile(candidate);
  }
  next();
});

function startServer() {
  const keyPath = process.env.HTTPS_KEY_PATH;
  const certPath = process.env.HTTPS_CERT_PATH;

  if (keyPath && certPath) {
    const options = {
      key: fs.readFileSync(keyPath),
      cert: fs.readFileSync(certPath)
    };
    https.createServer(options, app).listen(PORT, HOST, () => {
      console.log(`Forno website listening on https://${HOST}:${PORT}`);
    });
  } else {
    http.createServer(app).listen(PORT, HOST, () => {
      console.log(`Forno website listening on http://${HOST}:${PORT}`);
    });
  }
}

startServer();
