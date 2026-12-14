/* Family Cookbook — Admin Recipe Management */

let adminRecipes = [];

function toggleAdminPanel() {
  const panel = document.getElementById('adminPanel');
  panel.classList.toggle('hidden');
  if (!panel.classList.contains('hidden')) {
    loadAdminRecipes();
  }
}

// Tab switching
document.addEventListener('DOMContentLoaded', () => {
  document.querySelectorAll('.admin-tab').forEach(tab => {
    tab.addEventListener('click', () => {
      document.querySelectorAll('.admin-tab').forEach(t => t.classList.remove('active'));
      document.querySelectorAll('.admin-tab-content').forEach(c => c.classList.add('hidden'));
      tab.classList.add('active');
      const target = document.getElementById(tab.dataset.tab);
      if (target) target.classList.remove('hidden');
      if (tab.dataset.tab === 'recipes-tab') loadAdminRecipes();
    });
  });

  // Add recipe form
  const form = document.getElementById('addRecipeForm');
  if (form) {
    form.addEventListener('submit', async (e) => {
      e.preventDefault();
      const data = new FormData(form);
      const recipe = {
        title: data.get('title'),
        category: data.get('category') || 'other',
        description: data.get('description') || '',
        servings: data.get('servings') || '',
        ingredients: (data.get('ingredients') || '').split('\n').filter(Boolean),
        instructions: (data.get('instructions') || '').split('\n').filter(Boolean),
        nonna_notes: data.get('nonna_notes') || '',
        images: []
      };
      const status = document.getElementById('addRecipeStatus');
      try {
        const resp = await fetch('/api/recipes', {
          method: 'POST', headers: { 'Content-Type': 'application/json' },
          credentials: 'include', body: JSON.stringify(recipe)
        });
        const result = await resp.json();
        if (result.ok) {
          status.textContent = `✅ "${recipe.title}" added!`;
          form.reset();
          loadAdminRecipes();
          fetchRecipes();
        } else {
          status.textContent = `❌ ${result.error || 'Failed to add recipe'}`;
        }
      } catch (err) {
        status.textContent = `❌ ${err.message}`;
      }
    });
  }
});

// File handling
let pendingFile = null;

function handleFileSelect(event) {
  pendingFile = event.target.files[0];
  if (pendingFile) showImportOptions(pendingFile.name);
}

function handleFileDrop(event) {
  event.preventDefault();
  pendingFile = event.dataTransfer.files[0];
  if (pendingFile && pendingFile.name.endsWith('.json')) {
    showImportOptions(pendingFile.name);
  } else {
    document.getElementById('importStatus').textContent = '❌ Please drop a .json file';
  }
}

function showImportOptions(filename) {
  document.getElementById('importOptions').classList.remove('hidden');
  document.getElementById('fileName').textContent = `📎 ${filename}`;
  document.getElementById('importArea').classList.add('hidden');
  document.getElementById('importStatus').textContent = '';
}

async function importRecipes() {
  if (!pendingFile) return;
  const status = document.getElementById('importStatus');
  const mode = document.querySelector('input[name="importMode"]:checked').value;

  try {
    const text = await pendingFile.text();
    const recipes = JSON.parse(text);
    if (!Array.isArray(recipes)) throw new Error('JSON must be an array of recipes');

    const resp = await fetch('/api/recipes/import', {
      method: 'POST', headers: { 'Content-Type': 'application/json' },
      credentials: 'include', body: JSON.stringify({ recipes, mode })
    });
    const result = await resp.json();
    if (result.ok) {
      status.textContent = `✅ Imported ${result.count} recipes! Refreshing cookbook...`;
      pendingFile = null;
      setTimeout(() => {
        loadAdminRecipes();
        fetchRecipes();
        toggleAdminPanel();
      }, 1000);
    } else {
      status.textContent = `❌ ${result.error || 'Import failed'}`;
    }
  } catch (err) {
    status.textContent = `❌ ${err.message}`;
  }
}

// Recipe management
async function loadAdminRecipes() {
  try {
    const resp = await fetch('/api/recipes', { credentials: 'include' });
    const data = await resp.json();
    adminRecipes = data.recipes || [];
    renderAdminRecipes();
  } catch (err) {
    document.getElementById('adminRecipeList').innerHTML =
      `<p class="muted small">Error loading recipes: ${err.message}</p>`;
  }
}

function renderAdminRecipes() {
  const list = document.getElementById('adminRecipeList');
  const count = document.getElementById('adminRecipeCount');
  const search = document.getElementById('adminRecipeSearch');
  if (count) count.textContent = `${adminRecipes.length} recipe${adminRecipes.length !== 1 ? 's' : ''}`;

  const q = (search?.value || '').toLowerCase();
  const filtered = q ? adminRecipes.filter(r => (r.title || '').toLowerCase().includes(q)) : adminRecipes;

  if (filtered.length === 0) {
    list.innerHTML = '<p class="muted small">No recipes yet. Import a JSON file or add one manually.</p>';
    return;
  }

  list.innerHTML = filtered.map(r => `
    <div class="admin-recipe-item">
      <div class="admin-recipe-info">
        <strong>${esc(r.title || 'Untitled')}</strong>
        <span class="cat-tag">${esc(r.category || 'other')}</span>
      </div>
      <div class="admin-recipe-actions">
        <button class="btn-secondary small" onclick="exportSingleRecipe('${r.id}')">📋</button>
        <button class="btn-secondary small danger" onclick="deleteRecipe('${r.id}')">🗑️</button>
      </div>
    </div>
  `).join('');
}

// Search in admin
document.addEventListener('DOMContentLoaded', () => {
  const search = document.getElementById('adminRecipeSearch');
  if (search) {
    search.addEventListener('input', renderAdminRecipes);
  }
});

async function deleteRecipe(id) {
  if (!confirm('Delete this recipe? This cannot be undone.')) return;
  try {
    const resp = await fetch(`/api/recipes/${id}`, {
      method: 'DELETE', credentials: 'include'
    });
    const result = await resp.json();
    if (result.ok) {
      loadAdminRecipes();
      fetchRecipes();
    } else {
      alert(`Error: ${result.error || 'Delete failed'}`);
    }
  } catch (err) {
    alert(`Error: ${err.message}`);
  }
}

async function exportSingleRecipe(id) {
  const recipe = adminRecipes.find(r => r.id === id);
  if (!recipe) return;
  const blob = new Blob([JSON.stringify([recipe], null, 2)], { type: 'application/json' });
  const url = URL.createObjectURL(blob);
  const a = document.createElement('a');
  a.href = url;
  a.download = `${(recipe.title || 'recipe').replace(/[^a-z0-9]/gi, '-').toLowerCase()}.json`;
  a.click();
  URL.revokeObjectURL(url);
}

function esc(s) {
  if (!s) return '';
  const d = document.createElement('div');
  d.textContent = s;
  return d.innerHTML;
}
