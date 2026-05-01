/* =========================================
   EcoTrack — app.js
   Connects to Flask backend at /api/*
   ========================================= */

const API = ''; // Same origin; Flask serves on localhost:5000

// ---- NAVIGATION ---- //
const navBtns = document.querySelectorAll('.nav-btn');
const pages   = document.querySelectorAll('.page');

navBtns.forEach(btn => {
  btn.addEventListener('click', () => {
    const target = btn.dataset.page;
    navBtns.forEach(b => b.classList.remove('active'));
    pages.forEach(p => p.classList.remove('active'));
    btn.classList.add('active');
    document.getElementById(`page-${target}`).classList.add('active');
    closeSidebar();
    loadPage(target);
  });
});

// Mobile sidebar
const hamburger = document.getElementById('hamburger');
const sidebar   = document.getElementById('sidebar');
hamburger?.addEventListener('click', () => sidebar.classList.toggle('open'));
function closeSidebar() { sidebar.classList.remove('open'); }

// ---- TOAST ---- //
function showToast(msg, isErr = false) {
  const t = document.getElementById('toast');
  t.textContent = msg;
  t.className = 'toast show' + (isErr ? ' err' : '');
  setTimeout(() => t.className = 'toast', 3000);
}

// ---- DB STATUS ---- //
async function checkStatus() {
  const el  = document.getElementById('db-status');
  const dot = el.querySelector('.dot');
  try {
    const r = await fetch(`${API}/api/status`);
    if (r.ok) {
      el.innerHTML = '<span class="dot online"></span> Connected';
    } else {
      el.innerHTML = '<span class="dot offline"></span> DB Error';
    }
  } catch {
    el.innerHTML = '<span class="dot offline"></span> Offline';
  }
}

// ---- GENERIC FETCH HELPERS ---- //
async function apiFetch(path, opts = {}) {
  const res = await fetch(API + path, {
    headers: { 'Content-Type': 'application/json' },
    ...opts,
  });
  const data = await res.json();
  if (!res.ok) throw new Error(data.error || 'Request failed');
  return data;
}

function getVal(id) {
  return document.getElementById(id)?.value.trim();
}

function clearInputs(...ids) {
  ids.forEach(id => {
    const el = document.getElementById(id);
    if (el) el.value = '';
  });
}

function setMsg(id, msg, isErr = false) {
  const el = document.getElementById(id);
  if (!el) return;
  el.textContent = msg;
  el.className = 'form-msg' + (isErr ? ' err' : '');
  setTimeout(() => { if (el) el.textContent = ''; }, 4000);
}

function makeTable(tbody, rows, cols, actionFn) {
  if (!rows || rows.length === 0) {
    tbody.innerHTML = `<tr><td colspan="${cols}" class="loading">No records found.</td></tr>`;
    return;
  }
  tbody.innerHTML = rows.map(row =>
    `<tr>${Object.values(row).map(v =>
      `<td>${v ?? ''}</td>`
    ).join('')}
    <td>${actionFn ? actionFn(row) : ''}</td>
    </tr>`
  ).join('');
}

// ---- PAGE LOADER ---- //
function loadPage(page) {
  switch(page) {
    case 'dashboard':   loadDashboard(); break;
    case 'households':  loadHouseholds(); break;
    case 'collectors':  loadCollectors(); break;
    case 'waste-types': loadWasteTypes(); break;
    case 'records':     loadRecords(); break;
    case 'recycling':   loadRecycling(); break;
  }
}

// ---- DASHBOARD ---- //
async function loadDashboard() {
  try {
    const [stats, summary, wasteByType] = await Promise.all([
      apiFetch('/api/stats'),
      apiFetch('/api/summary'),
      apiFetch('/api/waste-by-type'),
    ]);

    document.getElementById('stat-households').textContent  = stats.households;
    document.getElementById('stat-collectors').textContent  = stats.collectors;
    document.getElementById('stat-collections').textContent = stats.records;
    document.getElementById('stat-quantity').textContent    = stats.total_waste;

    // Summary table
    const sumTbody = document.querySelector('#tbl-summary tbody');
    if (summary.length === 0) {
      sumTbody.innerHTML = `<tr><td colspan="2" class="loading">No data.</td></tr>`;
    } else {
      sumTbody.innerHTML = summary.map(s =>
        `<tr><td>${s.household_id}</td><td>${s.total_collected}</td></tr>`
      ).join('');
    }

    // Waste type bar chart
    const max = Math.max(...wasteByType.map(w => Number(w.total_quantity)), 1);
    const colors = ['#3dd68c','#60a5fa','#f9a03f','#c084fc','#f87171','#34d399'];
    const chartEl = document.getElementById('chart-waste');
    chartEl.innerHTML = wasteByType.map(({ category, total_quantity }, i) =>
      `<div class="chart-row">
        <div class="chart-label">${category}</div>
        <div class="chart-bar-wrap">
          <div class="chart-bar" style="width:${Math.round((Number(total_quantity)/max)*100)}%;background:${colors[i%colors.length]}">${total_quantity}</div>
        </div>
      </div>`
    ).join('') || '<p style="color:var(--text-muted);font-size:0.85rem">No data yet.</p>';

  } catch(e) {
    showToast('Could not load dashboard: ' + e.message, true);
  }
}

// ---- HOUSEHOLDS ---- //
async function loadHouseholds() {
  try {
    const data = await apiFetch('/api/households');
    const tbody = document.querySelector('#tbl-households tbody');
    if (!data.length) {
      tbody.innerHTML = `<tr><td colspan="4" class="loading">No households.</td></tr>`;
      return;
    }
    tbody.innerHTML = data.map(h =>
      `<tr>
        <td>${h.household_id}</td>
        <td>${h.address}</td>
        <td>${h.zone}</td>
        <td><button class="btn-del" onclick="deleteHousehold(${h.household_id})">Delete</button></td>
      </tr>`
    ).join('');
  } catch(e) {
    showToast('Error loading households', true);
  }
}

async function addHousehold() {
  const id   = getVal('hh-id');
  const addr = getVal('hh-addr');
  const zone = getVal('hh-zone');
  if (!id || !addr || !zone) return setMsg('hh-msg', 'All fields required.', true);
  try {
    await apiFetch('/api/households', {
      method: 'POST',
      body: JSON.stringify({ household_id: id, address: addr, zone }),
    });
    setMsg('hh-msg', 'Household added!');
    clearInputs('hh-id', 'hh-addr', 'hh-zone');
    loadHouseholds();
    showToast('Household added ✓');
  } catch(e) {
    setMsg('hh-msg', e.message, true);
  }
}

async function deleteHousehold(id) {
  if (!confirm(`Delete household ${id}?`)) return;
  try {
    await apiFetch(`/api/households/${id}`, { method: 'DELETE' });
    showToast('Deleted.');
    loadHouseholds();
    loadDashboard();
  } catch(e) {
    showToast(e.message, true);
  }
}

// ---- COLLECTORS ---- //
async function loadCollectors() {
  try {
    const data = await apiFetch('/api/collectors');
    const tbody = document.querySelector('#tbl-collectors tbody');
    if (!data.length) {
      tbody.innerHTML = `<tr><td colspan="4" class="loading">No collectors.</td></tr>`;
      return;
    }
    tbody.innerHTML = data.map(c =>
      `<tr>
        <td>${c.collector_id}</td>
        <td>${c.name}</td>
        <td>${c.contact_no}</td>
        <td><button class="btn-del" onclick="deleteCollector(${c.collector_id})">Delete</button></td>
      </tr>`
    ).join('');
  } catch(e) {
    showToast('Error loading collectors', true);
  }
}

async function addCollector() {
  const id      = getVal('col-id');
  const name    = getVal('col-name');
  const contact = getVal('col-contact');
  if (!id || !name || !contact) return setMsg('col-msg', 'All fields required.', true);
  try {
    await apiFetch('/api/collectors', {
      method: 'POST',
      body: JSON.stringify({ collector_id: id, name, contact_no: contact }),
    });
    setMsg('col-msg', 'Collector added!');
    clearInputs('col-id', 'col-name', 'col-contact');
    loadCollectors();
    showToast('Collector added ✓');
  } catch(e) {
    setMsg('col-msg', e.message, true);
  }
}

async function deleteCollector(id) {
  if (!confirm(`Delete collector ${id}?`)) return;
  try {
    await apiFetch(`/api/collectors/${id}`, { method: 'DELETE' });
    showToast('Deleted.');
    loadCollectors();
  } catch(e) {
    showToast(e.message, true);
  }
}

// ---- WASTE TYPES ---- //
async function loadWasteTypes() {
  try {
    const data = await apiFetch('/api/waste-types');
    const tbody = document.querySelector('#tbl-waste-types tbody');
    if (!data.length) {
      tbody.innerHTML = `<tr><td colspan="3" class="loading">No waste types.</td></tr>`;
      return;
    }
    tbody.innerHTML = data.map(w =>
      `<tr>
        <td>${w.type_id}</td>
        <td>${w.category}</td>
        <td><button class="btn-del" onclick="deleteWasteType(${w.type_id})">Delete</button></td>
      </tr>`
    ).join('');
  } catch(e) {
    showToast('Error loading waste types', true);
  }
}

async function addWasteType() {
  const id  = getVal('wt-id');
  const cat = getVal('wt-cat');
  if (!id || !cat) return setMsg('wt-msg', 'All fields required.', true);
  try {
    await apiFetch('/api/waste-types', {
      method: 'POST',
      body: JSON.stringify({ type_id: id, category: cat }),
    });
    setMsg('wt-msg', 'Waste type added!');
    clearInputs('wt-id', 'wt-cat');
    loadWasteTypes();
    showToast('Waste type added ✓');
  } catch(e) {
    setMsg('wt-msg', e.message, true);
  }
}

async function deleteWasteType(id) {
  if (!confirm(`Delete type ${id}?`)) return;
  try {
    await apiFetch(`/api/waste-types/${id}`, { method: 'DELETE' });
    showToast('Deleted.');
    loadWasteTypes();
  } catch(e) {
    showToast(e.message, true);
  }
}

// ---- COLLECTION RECORDS ---- //
async function loadRecords() {
  try {
    const data = await apiFetch('/api/records');
    const tbody = document.querySelector('#tbl-records tbody');
    if (!data.length) {
      tbody.innerHTML = `<tr><td colspan="7" class="loading">No records.</td></tr>`;
      return;
    }
    tbody.innerHTML = data.map(r =>
      `<tr>
        <td>${r.collection_id}</td>
        <td>${r.household_id}</td>
        <td>${r.collector_id}</td>
        <td>${r.type_id}</td>
        <td>${r.collection_date ? r.collection_date.split('T')[0] : ''}</td>
        <td>${r.quantity}</td>
        <td><button class="btn-del" onclick="deleteRecord(${r.collection_id})">Delete</button></td>
      </tr>`
    ).join('');
  } catch(e) {
    showToast('Error loading records', true);
  }
}

async function addRecord() {
  const id   = getVal('rec-id');
  const hh   = getVal('rec-hh');
  const col  = getVal('rec-col');
  const type = getVal('rec-type');
  const date = getVal('rec-date');
  const qty  = getVal('rec-qty');
  if (!id || !hh || !col || !type || !date || !qty)
    return setMsg('rec-msg', 'All fields required.', true);
  try {
    await apiFetch('/api/records', {
      method: 'POST',
      body: JSON.stringify({
        collection_id: id,
        household_id: hh,
        collector_id: col,
        type_id: type,
        collection_date: date,
        quantity: qty,
      }),
    });
    setMsg('rec-msg', 'Record logged!');
    clearInputs('rec-id','rec-hh','rec-col','rec-type','rec-date','rec-qty');
    loadRecords();
    showToast('Record logged ✓');
  } catch(e) {
    setMsg('rec-msg', e.message, true);
  }
}

async function deleteRecord(id) {
  if (!confirm(`Delete record ${id}?`)) return;
  try {
    await apiFetch(`/api/records/${id}`, { method: 'DELETE' });
    showToast('Deleted.');
    loadRecords();
  } catch(e) {
    showToast(e.message, true);
  }
}

// ---- RECYCLING CENTERS ---- //
async function loadRecycling() {
  try {
    const data = await apiFetch('/api/recycling-centers');
    const tbody = document.querySelector('#tbl-recycling tbody');
    if (!data.length) {
      tbody.innerHTML = `<tr><td colspan="4" class="loading">No centers.</td></tr>`;
      return;
    }
    tbody.innerHTML = data.map(c =>
      `<tr>
        <td>${c.center_id}</td>
        <td>${c.location}</td>
        <td>${c.capacity}</td>
        <td><button class="btn-del" onclick="deleteCenter(${c.center_id})">Delete</button></td>
      </tr>`
    ).join('');
  } catch(e) {
    showToast('Error loading centers', true);
  }
}

async function addRecyclingCenter() {
  const id  = getVal('rc-id');
  const loc = getVal('rc-loc');
  const cap = getVal('rc-cap');
  if (!id || !loc || !cap) return setMsg('rc-msg', 'All fields required.', true);
  try {
    await apiFetch('/api/recycling-centers', {
      method: 'POST',
      body: JSON.stringify({ center_id: id, location: loc, capacity: cap }),
    });
    setMsg('rc-msg', 'Center added!');
    clearInputs('rc-id', 'rc-loc', 'rc-cap');
    loadRecycling();
    showToast('Center added ✓');
  } catch(e) {
    setMsg('rc-msg', e.message, true);
  }
}

async function deleteCenter(id) {
  if (!confirm(`Delete center ${id}?`)) return;
  try {
    await apiFetch(`/api/recycling-centers/${id}`, { method: 'DELETE' });
    showToast('Deleted.');
    loadRecycling();
  } catch(e) {
    showToast(e.message, true);
  }
}

// ---- INIT ---- //
checkStatus();
loadDashboard();
