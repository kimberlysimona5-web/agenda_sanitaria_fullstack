const msgEl = document.getElementById('msg');
const medicoSelect = document.getElementById('medico_id');
const dataEl = document.getElementById('data');
const tabellaEl = document.getElementById('tabella');

let pazientiMap = new Map();
let mediciMap = new Map();

function escapeHtml(s) {
  return (s || '').toString().replace(/[&<>"']/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
}

function formatDt(iso) {
  if (!iso) return '';
  return iso.replace('T', ' ').slice(0, 16);
}

async function loadLists() {
  const pazienti = await apiRequest('/pazienti');
  const medici = await apiRequest('/medici');

  pazientiMap = new Map(pazienti.map(p => [p.id, `${p.cognome} ${p.nome}`]));
  mediciMap = new Map(medici.map(m => [m.id, `${m.cognome} ${m.nome}`]));

  medicoSelect.innerHTML = '';
  const optAll = document.createElement('option');
  optAll.value = '';
  optAll.textContent = 'Tutti i medici';
  medicoSelect.appendChild(optAll);

  medici.forEach(m => {
    const opt = document.createElement('option');
    opt.value = m.id;
    opt.textContent = `${m.cognome} ${m.nome}`;
    medicoSelect.appendChild(opt);
  });
}

async function loadAgenda() {
  tabellaEl.innerHTML = '';
  clearMessage(msgEl);

  const params = new URLSearchParams();
  if (medicoSelect.value) params.set('medico_id', medicoSelect.value);
  if (dataEl.value.trim()) params.set('data', dataEl.value.trim());

  try {
    const items = await apiRequest(`/appuntamenti/agenda?${params.toString()}`);

    if (!items.length) {
      showMessage(msgEl, 'Nessun appuntamento trovato con i filtri selezionati.', 'info');
    }

    items.forEach(a => {
      const tr = document.createElement('tr');
      const paz = pazientiMap.get(a.paziente_id) || `#${a.paziente_id}`;
      const med = mediciMap.get(a.medico_id) || `#${a.medico_id}`;
      tr.innerHTML = `
        <td>${formatDt(a.inizio)}</td>
        <td>${formatDt(a.fine)}</td>
        <td>${escapeHtml(paz)}</td>
        <td>${escapeHtml(med)}</td>
        <td>${escapeHtml(a.descrizione || '')}</td>
      `;
      tabellaEl.appendChild(tr);
    });

  } catch (e) {
    showMessage(msgEl, e.message, 'error');
  }
}

function resetFilters() {
  medicoSelect.value = '';
  dataEl.value = '';
  tabellaEl.innerHTML = '';
  clearMessage(msgEl);
}

async function init() {
  try {
    await loadLists();
    await loadAgenda();
  } catch (e) {
    showMessage(msgEl, e.message, 'error');
  }
}

document.getElementById('btn_filtra').addEventListener('click', loadAgenda);
document.getElementById('btn_reset').addEventListener('click', () => { resetFilters(); loadAgenda(); });

init();
