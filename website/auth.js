async function postJson(url, data) {
  const response = await fetch(url, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    credentials: 'include',
    body: JSON.stringify(data)
  });

  const payload = await response.json().catch(() => ({}));
  if (!response.ok) {
    throw new Error(payload.error || 'Request failed');
  }
  return payload;
}

function ensureAuthenticatedPage() {
  if (window.location.pathname.endsWith('app.html') || window.location.pathname === '/app') {
    fetch('/api/session', { credentials: 'include' })
      .then((response) => response.ok ? response.json() : Promise.reject())
      .then((data) => {
        const greeting = document.getElementById('userGreeting');
        if (greeting && data.displayName) {
          greeting.textContent = `Ciao, ${data.displayName}!`;
        }
        // Show admin button for admin users
        const adminBtn = document.getElementById('adminBtn');
        if (adminBtn && data.role === 'admin') {
          adminBtn.style.display = '';
          adminBtn.addEventListener('click', toggleAdminPanel);
        }
      })
      .catch(() => {
        window.location.href = '/';
      });
  }
}

document.addEventListener('DOMContentLoaded', () => {
  const loginForm = document.getElementById('loginForm');
  const logoutBtn = document.getElementById('logoutBtn');

  if (loginForm) {
    const statusEl = document.getElementById('loginStatus');
    loginForm.addEventListener('submit', async (event) => {
      event.preventDefault();
      const formData = new FormData(loginForm);
      statusEl.textContent = 'Checking the pantry...';

      try {
        await postJson('/api/login', {
          username: formData.get('username'),
          password: formData.get('password')
        });
        statusEl.textContent = 'Benvenuto -- entering the kitchen.';
        window.location.href = '/app.html';
      } catch (error) {
        statusEl.textContent = error.message;
      }
    });
  }

  if (logoutBtn) {
    logoutBtn.addEventListener('click', async () => {
      await fetch('/api/logout', { method: 'POST', credentials: 'include' });
      window.location.href = '/';
    });
  }

  ensureAuthenticatedPage();
});
