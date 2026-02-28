const msgEl = document.getElementById('msg');

const idEl = document.getElementById('medico_id');
const nomeEl = document.getElementById('nome');
const cognomeEl = document.getElementById('cognome');
const specEl = document.getElementById('specializzazione');
const telEl = document.getElementById('telefono');
const emailEl = document.getElementById('email');

const tabellaEl = document.getElementById('tabella');

function resetForm() {
  idEl.value = '';
  nomeEl.value = '';
  cognomeEl.value = '';
  specEl.value = '';
  telEl.value = '';
  emailEl.value = '';
  clearMessage(msgEl);
}

function fillForm(m) {
  idEl.value = m.id;
  nomeEl.value = m.nome || '';
  cognomeEl.value = m.cognome || '';
  specEl.value = m.specializzazione || '';
  telEl.value = m.telefono || '';
  emailEl.value = m.email || '';
}

function escapeHtml(s) {
  return (s || '').toString().replace(/[&<>"']/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
}

async function load() {
  tabellaEl.innerHTML = '';
  clearMessage(msgEl);

  try {
    const medici = await apiRequest('/medici');

    medici.forEach(m => {
      const tr = document.createElement('tr');
      tr.innerHTML = `
        <td>${m.id}</td>
        <td>${escapeHtml(m.cognome)} ${escapeHtml(m.nome)}</td>
        <td>${escapeHtml(m.specializzazione || '')}</td>
        <td>
          <button data-edit="${m.id}" class="secondary">Modifica</button>
          <button data-del="${m.id}" class="danger">Elimina</button>
        </td>
      `;
      tabellaEl.appendChild(tr);
    });

    tabellaEl.querySelectorAll('button[data-edit]').forEach(btn => {
      btn.addEventListener('click', async () => {
        const id = btn.getAttribute('data-edit');
        const m = await apiRequest(`/medici/${id}`);
        fillForm(m);
        showMessage(msgEl, 'Medico caricato in modifica.', 'info');
      });
    });

    tabellaEl.querySelectorAll('button[data-del]').forEach(btn => {
      btn.addEventListener('click', async () => {
        const id = btn.getAttribute('data-del');
        if (!confirm('Eliminare il medico selezionato?')) return;
        try {
          await apiRequest(`/medici/${id}`, { method: 'DELETE' });
          showMessage(msgEl, 'Medico eliminato.', 'ok');
          await load();
        } catch (e) {
          showMessage(msgEl, e.message, 'error');
        }
      });
    });

  } catch (e) {
    showMessage(msgEl, e.message, 'error');
  }
}

async function save() {
  clearMessage(msgEl);

  const payload = {
    nome: nomeEl.value.trim(),
    cognome: cognomeEl.value.trim(),
    specializzazione: specEl.value.trim() || null,
    telefono: telEl.value.trim() || null,
    email: emailEl.value.trim() || null,
  };

  if (!payload.nome || !payload.cognome) {
    showMessage(msgEl, 'Nome e cognome sono obbligatori.', 'error');
    return;
  }

  try {
    if (idEl.value) {
      await apiRequest(`/medici/${idEl.value}`, { method: 'PUT', body: payload });
      showMessage(msgEl, 'Medico aggiornato.', 'ok');
    } else {
      await apiRequest('/medici', { method: 'POST', body: payload });
      showMessage(msgEl, 'Medico inserito.', 'ok');
    }

    resetForm();
    await load();

  } catch (e) {
    showMessage(msgEl, e.message, 'error');
  }
}

document.getElementById('btn_salva').addEventListener('click', save);
document.getElementById('btn_reset').addEventListener('click', () => { resetForm(); });

load();
