// Semplice client API (fetch) per il backend.
// Modifica BASE_URL se il backend gira su un host/porta diversa.

const BASE_URL = 'http://127.0.0.1:5000/api';

async function apiRequest(path, { method = 'GET', body = null } = {}) {
  const opts = {
    method,
    headers: {
      'Content-Type': 'application/json'
    }
  };

  if (body !== null) {
    opts.body = JSON.stringify(body);
  }

  const res = await fetch(`${BASE_URL}${path}`, opts);

  let data = null;
  const contentType = res.headers.get('content-type') || '';
  if (contentType.includes('application/json')) {
    data = await res.json();
  } else {
    data = await res.text();
  }

  if (!res.ok) {
    const msg = (data && data.message) ? data.message : `Errore ${res.status}`;
    throw new Error(msg);
  }

  return data;
}

function showMessage(el, text, type = 'info') {
  el.textContent = text;
  el.className = `message ${type}`;
  el.style.display = 'block';
}

function clearMessage(el) {
  el.textContent = '';
  el.className = 'message';
  el.style.display = 'none';
}
