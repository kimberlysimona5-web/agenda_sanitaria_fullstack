const msgEl = document.getElementById('msg');

const idEl = document.getElementById('paziente_id');
const nomeEl = document.getElementById('nome');
const cognomeEl = document.getElementById('cognome');
const dataNascitaEl = document.getElementById('data_nascita');
const cfEl = document.getElementById('codice_fiscale');
const telEl = document.getElementById('telefono');
const emailEl = document.getElementById('email');
const indirizzoEl = document.getElementById('indirizzo');

const tabellaEl = document.getElementById('tabella');

function resetForm() {
  idEl.value = '';
  nomeEl.value = '';
  cognomeEl.value = '';
  dataNascitaEl.value = '';
  cfEl.value = '';
  telEl.value = '';
  emailEl.value = '';
  indirizzoEl.value = '';
  clearMessage(msgEl);
}

function fillForm(p) {
  idEl.value = p.id;
  nomeEl.value = p.nome || '';
  cognomeEl.value = p.cognome || '';
  dataNascitaEl.value = p.data_nascita || '';
  cfEl.value = p.codice_fiscale || '';
  telEl.value = p.telefono || '';
  emailEl.value = p.email || '';
  indirizzoEl.value = p.indirizzo || '';
}

function escapeHtml(s) {
  return (s || '').toString().replace(/[&<>"']/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
}

async function load() {
  tabellaEl.innerHTML = '';
  clearMessage(msgEl);

  try {
    const pazienti = await apiRequest('/pazienti');

    pazienti.forEach(p => {
      const tr = document.createElement('tr');
      tr.innerHTML = `
        <td>${p.id}</td>
        <td>${escapeHtml(p.cognome)} ${escapeHtml(p.nome)}<div class="small">CF: ${escapeHtml(p.codice_fiscale || '-')}</div></td>
        <td><div class="small">${escapeHtml(p.telefono || '')}</div><div class="small">${escapeHtml(p.email || '')}</div></td>
        <td>
          <button data-edit="${p.id}" class="secondary">Modifica</button>
          <button data-del="${p.id}" class="danger">Elimina</button>
        </td>
      `;
      tabellaEl.appendChild(tr);
    });

    tabellaEl.querySelectorAll('button[data-edit]').forEach(btn => {
      btn.addEventListener('click', async () => {
        const id = btn.getAttribute('data-edit');
        const p = await apiRequest(`/pazienti/${id}`);
        fillForm(p);
        showMessage(msgEl, 'Paziente caricato in modifica.', 'info');
      });
    });

    tabellaEl.querySelectorAll('button[data-del]').forEach(btn => {
      btn.addEventListener('click', async () => {
        const id = btn.getAttribute('data-del');
        if (!confirm('Eliminare il paziente selezionato?')) return;
        try {
          await apiRequest(`/pazienti/${id}`, { method: 'DELETE' });
          showMessage(msgEl, 'Paziente eliminato.', 'ok');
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
    data_nascita: dataNascitaEl.value.trim() || null,
    codice_fiscale: cfEl.value.trim() || null,
    telefono: telEl.value.trim() || null,
    email: emailEl.value.trim() || null,
    indirizzo: indirizzoEl.value.trim() || null,
  };

  if (!payload.nome || !payload.cognome) {
    showMessage(msgEl, 'Nome e cognome sono obbligatori.', 'error');
    return;
  }

  try {
    if (idEl.value) {
      await apiRequest(`/pazienti/${idEl.value}`, { method: 'PUT', body: payload });
      showMessage(msgEl, 'Paziente aggiornato.', 'ok');
    } else {
      await apiRequest('/pazienti', { method: 'POST', body: payload });
      showMessage(msgEl, 'Paziente inserito.', 'ok');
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
