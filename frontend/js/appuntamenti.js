const msgEl = document.getElementById('msg');

const idEl = document.getElementById('appuntamento_id');
const pazienteSelect = document.getElementById('paziente_id');
const medicoSelect = document.getElementById('medico_id');
const inizioEl = document.getElementById('inizio');
const fineEl = document.getElementById('fine');
const descrEl = document.getElementById('descrizione');

const tabellaEl = document.getElementById('tabella');

let pazientiMap = new Map();
let mediciMap = new Map();

function resetForm() {
  idEl.value = '';
  inizioEl.value = '';
  fineEl.value = '';
  descrEl.value = '';
  clearMessage(msgEl);
}

function normalizeIso(s) {
  const v = (s || '').trim();
  // Se manca la parte dei secondi, la aggiungo (YYYY-MM-DDTHH:MM -> ...:00)
  if (/^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}$/.test(v)) return `${v}:00`;
  return v;
}

function formatDt(iso) {
  if (!iso) return '';
  // iso può contenere secondi e fuso, qui facciamo una formattazione semplice
  return iso.replace('T', ' ').slice(0, 16);
}

function escapeHtml(s) {
  return (s || '').toString().replace(/[&<>"']/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
}

async function loadLists() {
  const pazienti = await apiRequest('/pazienti');
  const medici = await apiRequest('/medici');

  pazientiMap = new Map(pazienti.map(p => [p.id, `${p.cognome} ${p.nome}`]));
  mediciMap = new Map(medici.map(m => [m.id, `${m.cognome} ${m.nome}`]));

  pazienteSelect.innerHTML = '';
  pazienti.forEach(p => {
    const opt = document.createElement('option');
    opt.value = p.id;
    opt.textContent = `${p.cognome} ${p.nome}`;
    pazienteSelect.appendChild(opt);
  });

  medicoSelect.innerHTML = '';
  medici.forEach(m => {
    const opt = document.createElement('option');
    opt.value = m.id;
    opt.textContent = `${m.cognome} ${m.nome}`;
    medicoSelect.appendChild(opt);
  });
}

async function loadAppointments() {
  tabellaEl.innerHTML = '';
  clearMessage(msgEl);

  try {
    const items = await apiRequest('/appuntamenti');

    items.forEach(a => {
      const tr = document.createElement('tr');
      const paz = pazientiMap.get(a.paziente_id) || `#${a.paziente_id}`;
      const med = mediciMap.get(a.medico_id) || `#${a.medico_id}`;

      tr.innerHTML = `
        <td>${a.id}</td>
        <td>${formatDt(a.inizio)} — ${formatDt(a.fine)}</td>
        <td>${escapeHtml(paz)}</td>
        <td>${escapeHtml(med)}</td>
        <td>
          <button data-edit="${a.id}" class="secondary">Modifica</button>
          <button data-del="${a.id}" class="danger">Elimina</button>
        </td>
      `;
      tabellaEl.appendChild(tr);
    });

    tabellaEl.querySelectorAll('button[data-edit]').forEach(btn => {
      btn.addEventListener('click', async () => {
        const id = btn.getAttribute('data-edit');
        const a = await apiRequest(`/appuntamenti/${id}`);
        idEl.value = a.id;
        pazienteSelect.value = a.paziente_id;
        medicoSelect.value = a.medico_id;
        inizioEl.value = (a.inizio || '').slice(0, 16);
        fineEl.value = (a.fine || '').slice(0, 16);
        descrEl.value = a.descrizione || '';
        showMessage(msgEl, 'Appuntamento caricato in modifica.', 'info');
      });
    });

    tabellaEl.querySelectorAll('button[data-del]').forEach(btn => {
      btn.addEventListener('click', async () => {
        const id = btn.getAttribute('data-del');
        if (!confirm('Eliminare l\'appuntamento selezionato?')) return;
        try {
          await apiRequest(`/appuntamenti/${id}`, { method: 'DELETE' });
          showMessage(msgEl, 'Appuntamento eliminato.', 'ok');
          await loadAppointments();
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

  if (!pazienteSelect.value || !medicoSelect.value) {
    showMessage(msgEl, 'Selezionare paziente e medico.', 'error');
    return;
  }

  const inizio = normalizeIso(inizioEl.value);
  const fine = normalizeIso(fineEl.value);

  if (!inizio || !fine) {
    showMessage(msgEl, 'Inserire orario di inizio e fine.', 'error');
    return;
  }

  const payload = {
    paziente_id: Number(pazienteSelect.value),
    medico_id: Number(medicoSelect.value),
    inizio,
    fine,
    descrizione: descrEl.value.trim() || null
  };

  try {
    if (idEl.value) {
      await apiRequest(`/appuntamenti/${idEl.value}`, { method: 'PUT', body: payload });
      showMessage(msgEl, 'Appuntamento aggiornato.', 'ok');
    } else {
      await apiRequest('/appuntamenti', { method: 'POST', body: payload });
      showMessage(msgEl, 'Appuntamento creato.', 'ok');
    }

    resetForm();
    await loadAppointments();

  } catch (e) {
    showMessage(msgEl, e.message, 'error');
  }
}

async function init() {
  try {
    await loadLists();
    await loadAppointments();
  } catch (e) {
    showMessage(msgEl, e.message, 'error');
  }
}

document.getElementById('btn_salva').addEventListener('click', save);
document.getElementById('btn_reset').addEventListener('click', resetForm);

init();
