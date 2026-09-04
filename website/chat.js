/* Abbondanza — Recipe browser + Nonna Forno chat */

let allRecipes = [];
let activeCategory = 'all';

async function fetchRecipes() {
  const list = document.getElementById('recipesList');
  const filters = document.getElementById('categoryFilters');
  if (!list) return;

  list.innerHTML = '<p class="loading">Loading recipes from the cookbook...</p>';
  try {
    const response = await fetch('/api/recipes', { credentials: 'include' });
    const payload = await response.json();
    allRecipes = payload.recipes || [];

    if (!allRecipes.length) {
      list.classList.add('empty-state');
      list.innerHTML = '<p>No recipes loaded yet.</p>';
      return;
    }

    // Build category filters
    const cats = {};
    allRecipes.forEach(r => { cats[r.category || 'other'] = (cats[r.category || 'other'] || 0) + 1; });
    if (filters) {
      const catOrder = ['cookies', 'cakes', 'breads', 'pies', 'pastries', 'savory', 'other'];
      filters.innerHTML = `<button class="cat-btn active" data-cat="all">All (${allRecipes.length})</button>` +
        catOrder.filter(c => cats[c]).map(c =>
          `<button class="cat-btn" data-cat="${c}">${c.charAt(0).toUpperCase() + c.slice(1)} (${cats[c]})</button>`
        ).join('');
      filters.querySelectorAll('.cat-btn').forEach(btn => {
        btn.addEventListener('click', () => {
          filters.querySelectorAll('.cat-btn').forEach(b => b.classList.remove('active'));
          btn.classList.add('active');
          activeCategory = btn.dataset.cat;
          renderRecipes();
        });
      });
    }

    renderRecipes();
  } catch (error) {
    list.innerHTML = `<p>Could not load recipes: ${error.message}</p>`;
  }
}

function renderRecipes() {
  const list = document.getElementById('recipesList');
  const filtered = activeCategory === 'all' ? allRecipes : allRecipes.filter(r => r.category === activeCategory);
  const counter = document.getElementById('recipeCount');
  if (counter) counter.textContent = `${filtered.length} recipe${filtered.length !== 1 ? 's' : ''}`;

  list.classList.remove('empty-state');
  list.innerHTML = filtered.map((r, i) => {
    const imgs = (r.images || []).map(f =>
      `<img src="/recipe-images/${encodeURIComponent(f)}" alt="Original scan" class="recipe-scan" loading="lazy" onclick="openLightbox(this.src)" />`
    ).join('');

    return `
    <article class="recipe-card" data-idx="${i}">
      <div class="recipe-header" onclick="toggleRecipe(this)">
        <div class="recipe-header-text">
          ${(r.images && r.images.length) ? `<img src="/recipe-images/${encodeURIComponent(r.images[0])}" class="recipe-thumb" loading="lazy" />` : ''}
          <div>
            <h3>${esc(r.title || r.original_title || 'Untitled')}</h3>
            ${r.original_title && r.original_title !== r.title ? `<p class="recipe-orig">${esc(r.original_title)}</p>` : ''}
            <p class="recipe-meta">
              <span class="cat-tag">${esc(r.category || 'other')}</span>
              ${r.servings ? `<span>Serves ${esc(r.servings)}</span>` : ''}
              ${r.prep_time && r.prep_time !== 'varies' ? `<span>Prep: ${esc(r.prep_time)}</span>` : ''}
              ${r.cook_time && r.cook_time !== 'varies' ? `<span>Cook: ${esc(r.cook_time)}</span>` : ''}
            </p>
          </div>
        </div>
        <span class="expand-icon">▸</span>
      </div>
      <div class="recipe-body hidden">
        ${imgs ? `<div class="recipe-scans">${imgs}</div>` : ''}
        ${r.description ? `<p class="recipe-desc">${esc(r.description)}</p>` : ''}
        ${r.ingredients && r.ingredients.length ? `
          <div class="recipe-section">
            <h4>Ingredients</h4>
            <ul>${r.ingredients.map(ing => `<li>${esc(ing)}</li>`).join('')}</ul>
          </div>` : ''}
        ${r.instructions && r.instructions.length ? `
          <div class="recipe-section">
            <h4>Instructions</h4>
            <ol>${r.instructions.map(step => `<li>${esc(step)}</li>`).join('')}</ol>
          </div>` : ''}
        ${r.nonna_notes ? `
          <div class="nonna-note">
            <strong>Nonna's Notes:</strong> ${esc(r.nonna_notes)}
          </div>` : ''}
      </div>
    </article>`;
  }).join('');
}

function toggleRecipe(header) {
  const card = header.closest('.recipe-card');
  const body = card.querySelector('.recipe-body');
  const icon = card.querySelector('.expand-icon');
  body.classList.toggle('hidden');
  icon.textContent = body.classList.contains('hidden') ? '▸' : '▾';
}

function esc(s) {
  const d = document.createElement('div');
  d.textContent = s;
  return d.innerHTML;
}

function openLightbox(src) {
  const existing = document.getElementById('lightbox');
  if (existing) existing.remove();
  const lb = document.createElement('div');
  lb.id = 'lightbox';
  lb.onclick = () => lb.remove();
  lb.innerHTML = `<img src="${src}" alt="Recipe scan" />`;
  document.body.appendChild(lb);
}

/* Chat */
function appendMessage(role, text) {
  const wrap = document.getElementById('chatMessages');
  const article = document.createElement('article');
  article.className = `message ${role}`;

  // Convert markdown-style bold and newlines
  const formatted = text
    .replace(/\*\*(.*?)\*\*/g, '<strong>$1</strong>')
    .replace(/\n- /g, '\n• ')
    .replace(/\n(\d+)\. /g, '\n$1. ')
    .replace(/\n/g, '<br>');

  article.innerHTML = `
    <div class="bubble">
      <strong>${role === 'user' ? 'You' : '👵 Nonna Forno'}</strong>
      <div class="bubble-text">${role === 'user' ? esc(text) : formatted}</div>
    </div>
  `;
  wrap.appendChild(article);
  wrap.scrollTop = wrap.scrollHeight;
}

function setTyping(on) {
  const existing = document.getElementById('typingIndicator');
  if (existing) existing.remove();
  if (!on) return;
  const wrap = document.getElementById('chatMessages');
  const el = document.createElement('article');
  el.id = 'typingIndicator';
  el.className = 'message nonna typing';
  el.innerHTML = '<div class="bubble"><strong>👵 Nonna Forno</strong><p class="dots">thinking<span>.</span><span>.</span><span>.</span></p></div>';
  wrap.appendChild(el);
  wrap.scrollTop = wrap.scrollHeight;
}

document.addEventListener('DOMContentLoaded', () => {
  const form = document.getElementById('chatForm');
  const input = document.getElementById('chatInput');
  const refreshRecipes = document.getElementById('refreshRecipes');
  const searchInput = document.getElementById('recipeSearch');

  if (refreshRecipes) {
    refreshRecipes.addEventListener('click', fetchRecipes);
    fetchRecipes();
  }

  if (searchInput) {
    searchInput.addEventListener('input', () => {
      const q = searchInput.value.toLowerCase();
      document.querySelectorAll('.recipe-card').forEach(card => {
        const title = card.querySelector('h3').textContent.toLowerCase();
        card.style.display = title.includes(q) ? '' : 'none';
      });
    });
  }

  if (!form || !input) return;

  let chatBusy = false;

  async function sendChat() {
    if (chatBusy) return;
    const message = input.value.trim();
    if (!message) return;

    chatBusy = true;
    appendMessage('user', message);
    input.value = '';
    input.disabled = true;
    setTyping(true);

    try {
      const response = await fetch('/api/chat', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        credentials: 'include',
        body: JSON.stringify({ message })
      });
      const payload = await response.json();
      setTyping(false);
      if (!response.ok) {
        throw new Error(payload.error || 'Chat failed');
      }
      appendMessage('nonna', payload.reply || 'Madonna mia, I need a moment.');
    } catch (error) {
      setTyping(false);
      appendMessage('nonna', `Madonna mia — ${error.message}`);
    } finally {
      chatBusy = false;
      input.disabled = false;
      input.focus();
    }
  }

  form.addEventListener('submit', (event) => {
    event.preventDefault();
    event.stopPropagation();
    sendChat();
    return false;
  });

  // Allow Enter to send, Shift+Enter for newline
  input.addEventListener('keydown', (e) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      e.stopPropagation();
      sendChat();
    }
  });
});
