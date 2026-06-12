'use strict';
const API = '/api';
const state = { currentPage: 'dashboard', currentPatientId: null, currentProfileTab: 'overview', patients: [] };

// ── Utilities ────────────────────────────────────────────────────────────────
async function api(method, path, body) {
  const opts = { method, headers: { 'Content-Type': 'application/json' } };
  if (body) opts.body = JSON.stringify(body);
  const res = await fetch(API + path, opts);
  if (!res.ok) { const e = await res.json().catch(() => ({})); throw new Error(e.detail || res.statusText); }
  return res.json();
}
const get  = (path) => api('GET', path);
const post = (path, body) => api('POST', path, body);
const put  = (path, body) => api('PUT', path, body);
const del  = (path) => api('DELETE', path);

function toast(msg, type = 'info') {
  const c = document.getElementById('toastContainer');
  const t = document.createElement('div');
  t.className = `toast ${type}`;
  t.innerHTML = `<span>${type === 'success' ? '✓' : type === 'error' ? '✕' : 'ℹ'}</span><span>${msg}</span>`;
  c.appendChild(t);
  setTimeout(() => t.remove(), 3500);
}

function closeModal(id) { document.getElementById(id).style.display = 'none'; }
function openModal(id)  { document.getElementById(id).style.display = 'flex'; }

function riskColor(level) {
  return { low: '#10b981', moderate: '#f59e0b', high: '#ef4444', critical: '#ef4444' }[level] || '#94a3b8';
}

function riskBadge(level) {
  return `<span class="risk-badge risk-${level}">${level.toUpperCase()}</span>`;
}

function formatDate(d) {
  if (!d) return '—';
  return new Date(d).toLocaleDateString('en-IN', { day: '2-digit', month: 'short', year: 'numeric' });
}

let _searchTimer;
function debounceSearch(val) {
  clearTimeout(_searchTimer);
  _searchTimer = setTimeout(() => loadPatients(val), 350);
}

// ── Navigation ────────────────────────────────────────────────────────────────
function navigate(page) {
  document.querySelectorAll('.page').forEach(p => p.classList.remove('active'));
  document.querySelectorAll('.nav-item').forEach(n => n.classList.remove('active'));
  document.getElementById(`page-${page}`).classList.add('active');
  const navBtn = document.querySelector(`[data-page="${page}"]`);
  if (navBtn) navBtn.classList.add('active');
  state.currentPage = page;
  const titles = { dashboard: 'Dashboard', patients: 'Patients', suggest: 'Medicine AI', risk: 'Risk Analysis', medicines: 'Medicine Database', profile: 'Patient Profile' };
  document.getElementById('pageTitle').textContent = titles[page] || page;
  if (page === 'dashboard') loadDashboard();
  if (page === 'patients')  loadPatients();
  if (page === 'suggest')   populatePatientSelects();
  if (page === 'risk')      populatePatientSelects();
  if (page === 'medicines') loadMedicines();
}

// ── Dashboard ─────────────────────────────────────────────────────────────────
async function loadDashboard() {
  try {
    const d = await get('/dashboard');
    document.getElementById('statPatients').textContent = d.total_patients;
    document.getElementById('statVisits').textContent = d.total_visits;
    document.getElementById('statPrescriptions').textContent = d.total_prescriptions;
    document.getElementById('statHighRisk').textContent = d.high_risk_patients;
    const list = document.getElementById('recentPatients');
    if (!d.recent_patients.length) { list.innerHTML = '<div class="nav-placeholder">No patients yet.</div>'; return; }
    list.innerHTML = d.recent_patients.map(p => `
      <div class="recent-item" onclick="openProfile(${p.id})">
        <div>
          <div class="recent-name">${p.full_name}</div>
          <div class="recent-meta">${p.age}y · ${p.gender} · ${p.blood_group || 'Unknown'}</div>
        </div>
        <div>${riskBadge('low')}</div>
      </div>`).join('');
  } catch(e) { toast('Failed to load dashboard: ' + e.message, 'error'); }
}

// ── Patients ──────────────────────────────────────────────────────────────────
async function loadPatients(search = '') {
  const grid = document.getElementById('patientsGrid');
  grid.innerHTML = '<div class="nav-placeholder">Loading…</div>';
  try {
    const patients = await get(`/patients?search=${encodeURIComponent(search)}`);
    state.patients = patients;
    if (!patients.length) { grid.innerHTML = '<div class="empty-notes"><div class="empty-notes-icon">👥</div><h3>No patients found</h3><p>Register your first patient to get started.</p></div>'; return; }
    grid.innerHTML = patients.map(p => {
      const initials = p.full_name.split(' ').map(w => w[0]).join('').toUpperCase().slice(0, 2);
      const avatarClass = p.gender === 'female' ? 'avatar-female' : p.gender === 'male' ? 'avatar-male' : 'avatar-other';
      const conditions = (p.chronic_conditions || '').split(',').filter(Boolean);
      const tags = conditions.slice(0, 3).map(c => `<span class="pc-tag">${c.trim()}</span>`).join('');
      return `<div class="patient-card">
        <div class="pc-top">
          <div class="pc-avatar ${avatarClass}">${initials}</div>
          <div><div class="pc-name">${p.full_name}</div><div class="pc-meta">${p.age}y · ${p.gender} · ${p.blood_group || 'Unknown'} · ${p.contact_phone || '—'}</div></div>
        </div>
        <div class="pc-tags">${tags || '<span class="pc-meta">No conditions recorded</span>'}</div>
        <div class="pc-actions">
          <button class="pc-btn pc-btn-primary" onclick="openProfile(${p.id})">View Profile</button>
          <button class="pc-btn pc-btn-primary" onclick="openEditPatient(${p.id})">Edit</button>
          <button class="pc-btn pc-btn-danger" onclick="confirmDelete('patient',${p.id},'${p.full_name}')">Delete</button>
        </div>
      </div>`;
    }).join('');
  } catch(e) { toast('Failed to load patients: ' + e.message, 'error'); }
}

// ── Patient Modal ─────────────────────────────────────────────────────────────
function openNewPatientModal() {
  document.getElementById('patientModalTitle').textContent = 'Register New Patient';
  document.getElementById('editPatientId').value = '';
  ['pFullName','pDob','pPhone','pEmail','pAddress','pEmergency','pAllergies','pChronic','pMeds'].forEach(id => document.getElementById(id).value = '');
  ['pDiabetes','pHypertension','pHeartDisease','pKidneyDisease','pLiverDisease','pSmoking','pAlcohol'].forEach(id => document.getElementById(id).checked = false);
  document.getElementById('pGender').value = 'male';
  document.getElementById('pBloodGroup').value = '';
  openModal('patientModal');
}

async function openEditPatient(pid) {
  try {
    const p = await get(`/patients/${pid}`);
    document.getElementById('patientModalTitle').textContent = 'Edit Patient';
    document.getElementById('editPatientId').value = pid;
    document.getElementById('pFullName').value = p.full_name || '';
    document.getElementById('pDob').value = p.date_of_birth || '';
    document.getElementById('pAge').value = p.age || '';
    document.getElementById('pGender').value = p.gender || 'male';
    document.getElementById('pBloodGroup').value = p.blood_group || '';
    document.getElementById('pPhone').value = p.contact_phone || '';
    document.getElementById('pEmail').value = p.contact_email || '';
    document.getElementById('pAddress').value = p.address || '';
    document.getElementById('pEmergency').value = p.emergency_contact || '';
    document.getElementById('pAllergies').value = p.allergies || '';
    document.getElementById('pChronic').value = p.chronic_conditions || '';
    document.getElementById('pMeds').value = p.current_medications || '';
    document.getElementById('pDiabetes').checked = p.diabetes;
    document.getElementById('pHypertension').checked = p.hypertension;
    document.getElementById('pHeartDisease').checked = p.heart_disease;
    document.getElementById('pKidneyDisease').checked = p.kidney_disease;
    document.getElementById('pLiverDisease').checked = p.liver_disease;
    document.getElementById('pSmoking').checked = p.smoking;
    document.getElementById('pAlcohol').checked = p.alcohol;
    openModal('patientModal');
  } catch(e) { toast('Failed to load patient: ' + e.message, 'error'); }
}

async function savePatient() {
  const name = document.getElementById('pFullName').value.trim();
  const dob  = document.getElementById('pDob').value;
  const age  = parseInt(document.getElementById('pAge').value);
  if (!name || !dob || !age) { toast('Name, date of birth and age are required.', 'error'); return; }
  const payload = {
    full_name: name, date_of_birth: dob, age,
    gender: document.getElementById('pGender').value,
    blood_group: document.getElementById('pBloodGroup').value || null,
    contact_phone: document.getElementById('pPhone').value || null,
    contact_email: document.getElementById('pEmail').value || null,
    address: document.getElementById('pAddress').value || null,
    emergency_contact: document.getElementById('pEmergency').value || null,
    allergies: document.getElementById('pAllergies').value,
    chronic_conditions: document.getElementById('pChronic').value,
    current_medications: document.getElementById('pMeds').value,
    diabetes: document.getElementById('pDiabetes').checked,
    hypertension: document.getElementById('pHypertension').checked,
    heart_disease: document.getElementById('pHeartDisease').checked,
    kidney_disease: document.getElementById('pKidneyDisease').checked,
    liver_disease: document.getElementById('pLiverDisease').checked,
    smoking: document.getElementById('pSmoking').checked,
    alcohol: document.getElementById('pAlcohol').checked,
  };
  const editId = document.getElementById('editPatientId').value;
  try {
    if (editId) { await put(`/patients/${editId}`, payload); toast('Patient updated!', 'success'); }
    else { await post('/patients', payload); toast('Patient registered!', 'success'); }
    closeModal('patientModal');
    loadPatients();
    loadDashboard();
  } catch(e) { toast('Save failed: ' + e.message, 'error'); }
}

// ── Patient Profile ────────────────────────────────────────────────────────────
async function openProfile(pid) {
  state.currentPatientId = pid;
  navigate('profile');
  document.querySelector('[data-page="profile"]') && null;
  document.getElementById('page-profile').classList.add('active');
  document.getElementById('page-patients').classList.remove('active');
  try {
    const p = await get(`/patients/${pid}`);
    renderProfileHeader(p);
    switchProfileTab('overview');
  } catch(e) { toast('Failed to load profile: ' + e.message, 'error'); }
}

function renderProfileHeader(p) {
  const initials = p.full_name.split(' ').map(w => w[0]).join('').toUpperCase().slice(0, 2);
  const avatarClass = p.gender === 'female' ? 'avatar-female' : p.gender === 'male' ? 'avatar-male' : 'avatar-other';
  const allergies = (p.allergies || '').split(',').filter(Boolean).map(a => `<span class="allergy-tag">⚠ ${a.trim()}</span>`).join('');
  const conditions = (p.chronic_conditions || '').split(',').filter(Boolean).map(c => `<span class="condition-tag">${c.trim()}</span>`).join('');
  document.getElementById('profileHeader').innerHTML = `
    <div class="ph-top">
      <div class="ph-avatar ${avatarClass}">${initials}</div>
      <div>
        <div class="ph-name">${p.full_name}</div>
        <div class="ph-sub">${p.age}y · ${p.gender} · ${p.blood_group || 'Unknown blood group'} · ${p.contact_phone || 'No phone'}</div>
      </div>
      <div style="margin-left:auto;display:flex;gap:8px;">
        <button class="btn-primary btn-sm" onclick="openEditPatient(${p.id})">✎ Edit</button>
        <button class="btn-primary btn-sm" style="background:linear-gradient(135deg,#7c3aed,#6d28d9)" onclick="loadRiskAnalysisProfile(${p.id})">📊 Risk</button>
      </div>
    </div>
    <div class="ph-meta">
      ${p.email ? `<span class="ph-chip">✉ ${p.contact_email}</span>` : ''}
      ${p.emergency_contact ? `<span class="ph-chip">🆘 ${p.emergency_contact}</span>` : ''}
      ${p.diabetes ? '<span class="ph-chip warn">Diabetes</span>' : ''}
      ${p.hypertension ? '<span class="ph-chip warn">Hypertension</span>' : ''}
      ${p.heart_disease ? '<span class="ph-chip alert">Heart Disease</span>' : ''}
      ${p.kidney_disease ? '<span class="ph-chip alert">Kidney Disease</span>' : ''}
      ${p.liver_disease ? '<span class="ph-chip alert">Liver Disease</span>' : ''}
      ${p.smoking ? '<span class="ph-chip warn">Smoker</span>' : ''}
    </div>
    ${allergies ? `<div class="allergy-tags" style="margin-top:10px">${allergies}</div>` : ''}
    ${conditions ? `<div class="allergy-tags" style="margin-top:6px">${conditions}</div>` : ''}`;
}

async function switchProfileTab(tab) {
  state.currentProfileTab = tab;
  document.querySelectorAll('.ptab').forEach(b => b.classList.toggle('active', b.dataset.ptab === tab));
  const pid = state.currentPatientId;
  const content = document.getElementById('profileContent');
  if (tab === 'overview') renderOverview(pid);
  else if (tab === 'history') { content.innerHTML = '<div class="nav-placeholder">Loading…</div>'; renderHistory(pid); }
  else if (tab === 'prescriptions') { content.innerHTML = '<div class="nav-placeholder">Loading…</div>'; renderPrescriptions(pid); }
  else if (tab === 'risk') { content.innerHTML = '<div class="nav-placeholder">Loading risk analysis…</div>'; loadRiskAnalysisProfile(pid); }
}

async function renderOverview(pid) {
  try {
    const p = await get(`/patients/${pid}`);
    document.getElementById('profileContent').innerHTML = `
      <div class="overview-grid">
        <div class="info-section">
          <h4>Personal Details</h4>
          <div class="info-row"><span class="label">Date of Birth</span><span class="value">${p.date_of_birth}</span></div>
          <div class="info-row"><span class="label">Age</span><span class="value">${p.age} years</span></div>
          <div class="info-row"><span class="label">Gender</span><span class="value">${p.gender}</span></div>
          <div class="info-row"><span class="label">Blood Group</span><span class="value">${p.blood_group || '—'}</span></div>
          <div class="info-row"><span class="label">Phone</span><span class="value">${p.contact_phone || '—'}</span></div>
          <div class="info-row"><span class="label">Email</span><span class="value">${p.contact_email || '—'}</span></div>
          <div class="info-row"><span class="label">Address</span><span class="value">${p.address || '—'}</span></div>
          <div class="info-row"><span class="label">Emergency</span><span class="value">${p.emergency_contact || '—'}</span></div>
        </div>
        <div class="info-section">
          <h4>Medical Summary</h4>
          <div class="info-row"><span class="label">Allergies</span><span class="value" style="color:#ef4444">${p.allergies || 'None known'}</span></div>
          <div class="info-row"><span class="label">Conditions</span><span class="value">${p.chronic_conditions || 'None'}</span></div>
          <div class="info-row"><span class="label">Medications</span><span class="value">${p.current_medications || 'None'}</span></div>
          <div class="info-row"><span class="label">Diabetes</span><span class="value">${p.diabetes ? '✓ Yes' : '✗ No'}</span></div>
          <div class="info-row"><span class="label">Hypertension</span><span class="value">${p.hypertension ? '✓ Yes' : '✗ No'}</span></div>
          <div class="info-row"><span class="label">Heart Disease</span><span class="value">${p.heart_disease ? '✓ Yes' : '✗ No'}</span></div>
          <div class="info-row"><span class="label">Kidney Disease</span><span class="value">${p.kidney_disease ? '✓ Yes' : '✗ No'}</span></div>
          <div class="info-row"><span class="label">Smoker</span><span class="value">${p.smoking ? '✓ Yes' : '✗ No'}</span></div>
        </div>
      </div>`;
  } catch(e) { toast('Error: ' + e.message, 'error'); }
}

async function renderHistory(pid) {
  const content = document.getElementById('profileContent');
  try {
    const history = await get(`/patients/${pid}/history`);
    let html = `<div class="section-actions">
      <button class="btn-primary btn-sm" onclick="openHistoryModal(${pid})">＋ Add Visit Record</button>
    </div>`;
    if (!history.length) { html += '<div class="nav-placeholder">No visit records yet. Add the first one!</div>'; }
    else history.forEach(h => {
      const bp = (h.vital_bp_systolic && h.vital_bp_diastolic) ? `${h.vital_bp_systolic}/${h.vital_bp_diastolic}` : '—';
      html += `<div class="visit-card">
        <div class="visit-header">
          <div><div class="visit-date">${formatDate(h.visit_date)}</div><div class="visit-doctor">Dr. ${h.doctor_name || 'Unknown'} · ${h.department || '—'}</div></div>
          <button class="pc-btn pc-btn-danger btn-sm" onclick="confirmDelete('history',${h.id},'this visit record')">Delete</button>
        </div>
        <div class="visit-complaint">${h.chief_complaint}</div>
        ${h.diagnosis ? `<div class="visit-row"><div><div class="visit-label">Diagnosis</div><div class="visit-val">${h.diagnosis}</div></div></div>` : ''}
        ${h.symptoms ? `<div class="visit-row"><div><div class="visit-label">Symptoms</div><div class="visit-val">${h.symptoms}</div></div></div>` : ''}
        <div class="vitals-grid">
          <div class="vital-item"><div class="vital-num">${bp}</div><div class="vital-label">BP (mmHg)</div></div>
          <div class="vital-item"><div class="vital-num">${h.vital_heart_rate || '—'}</div><div class="vital-label">Heart Rate</div></div>
          <div class="vital-item"><div class="vital-num">${h.vital_temperature || '—'}</div><div class="vital-label">Temp (°C)</div></div>
          <div class="vital-item"><div class="vital-num">${h.vital_weight || '—'}</div><div class="vital-label">Weight (kg)</div></div>
          <div class="vital-item"><div class="vital-num">${h.vital_spo2 || '—'}</div><div class="vital-label">SpO₂ (%)</div></div>
        </div>
        ${h.lab_notes ? `<div class="visit-row"><div><div class="visit-label">Lab Notes</div><div class="visit-val">${h.lab_notes}</div></div></div>` : ''}
        ${h.notes ? `<div class="visit-row"><div><div class="visit-label">Doctor Notes</div><div class="visit-val">${h.notes}</div></div></div>` : ''}
        ${h.follow_up_date ? `<div class="visit-row"><div><div class="visit-label">Follow-up</div><div class="visit-val" style="color:#f59e0b">${h.follow_up_date}</div></div></div>` : ''}
      </div>`;
    });
    content.innerHTML = html;
  } catch(e) { content.innerHTML = '<div class="nav-placeholder">Error loading history.</div>'; }
}

async function renderPrescriptions(pid) {
  const content = document.getElementById('profileContent');
  try {
    const rxList = await get(`/patients/${pid}/prescriptions`);
    let html = `<div class="section-actions">
      <button class="btn-primary btn-sm" onclick="openPrescriptionModal(${pid})">＋ New Prescription</button>
    </div>`;
    if (!rxList.length) { html += '<div class="nav-placeholder">No prescriptions yet.</div>'; }
    else rxList.forEach(rx => {
      const rows = rx.items.map(item => `
        <tr>
          <td><strong>${item.medicine_name}</strong>${item.generic_name ? `<br><small style="color:#64748b">${item.generic_name}</small>` : ''}</td>
          <td>${item.dosage || '—'}</td>
          <td>${item.frequency || '—'}</td>
          <td>${item.duration || '—'}</td>
          <td>${item.instructions || '—'}</td>
        </tr>`).join('');
      html += `<div class="rx-card">
        <div class="rx-header">
          <div>
            <div class="rx-title">Rx #${rx.id} — ${rx.diagnosis_summary || 'General'}</div>
            <div style="font-size:.75rem;color:#64748b">Dr. ${rx.doctor_name || 'Unknown'} · ${formatDate(rx.prescribed_date)}</div>
          </div>
          <div style="display:flex;gap:8px;align-items:center">
            <span class="rx-badge-active">${rx.is_active ? 'Active' : 'Inactive'}</span>
            <button class="pc-btn pc-btn-danger btn-sm" onclick="confirmDelete('prescription',${rx.id},'this prescription')">Delete</button>
          </div>
        </div>
        ${rx.notes ? `<div style="font-size:.8rem;color:#94a3b8;margin-bottom:8px">Note: ${rx.notes}</div>` : ''}
        <table class="rx-table">
          <thead><tr><th>Medicine</th><th>Dosage</th><th>Frequency</th><th>Duration</th><th>Instructions</th></tr></thead>
          <tbody>${rows}</tbody>
        </table>
      </div>`;
    });
    content.innerHTML = html;
  } catch(e) { content.innerHTML = '<div class="nav-placeholder">Error loading prescriptions.</div>'; }
}

// -- History Modal -------------------------------------------------------------
function openHistoryModal(pid) {
  document.getElementById("historyPatientId").value = pid;
  ["hComplaint","hSymptoms","hDiagnosis","hDoctor","hDept","hFollowup","hLab","hNotes"].forEach(id => document.getElementById(id).value = "");
  ["hBpS","hBpD","hHr","hTemp","hWeight","hSpo2"].forEach(id => document.getElementById(id).value = "");
  document.getElementById("hVisitDate").value = new Date().toISOString().slice(0,16);
  openModal("historyModal");
}

async function saveHistory() {
  const pid = document.getElementById("historyPatientId").value;
  const complaint = document.getElementById("hComplaint").value.trim();
  if (!complaint) { toast("Chief complaint is required.", "error"); return; }
  const payload = {
    patient_id: parseInt(pid), chief_complaint: complaint,
    visit_date: document.getElementById("hVisitDate").value || null,
    symptoms: document.getElementById("hSymptoms").value,
    diagnosis: document.getElementById("hDiagnosis").value,
    doctor_name: document.getElementById("hDoctor").value || null,
    department: document.getElementById("hDept").value || null,
    follow_up_date: document.getElementById("hFollowup").value || null,
    lab_notes: document.getElementById("hLab").value || null,
    notes: document.getElementById("hNotes").value || null,
    vital_bp_systolic: parseInt(document.getElementById("hBpS").value) || null,
    vital_bp_diastolic: parseInt(document.getElementById("hBpD").value) || null,
    vital_heart_rate: parseInt(document.getElementById("hHr").value) || null,
    vital_temperature: parseFloat(document.getElementById("hTemp").value) || null,
    vital_weight: parseFloat(document.getElementById("hWeight").value) || null,
    vital_spo2: parseFloat(document.getElementById("hSpo2").value) || null,
  };
  try {
    await post("/history", payload);
    toast("Visit record saved!", "success");
    closeModal("historyModal");
    renderHistory(pid);
    loadDashboard();
  } catch(e) { toast("Failed to save: " + e.message, "error"); }
}

// -- Prescription Modal --------------------------------------------------------
function openPrescriptionModal(pid) {
  document.getElementById("rxPatientId").value = pid;
  ["rxDoctor","rxDiagnosis","rxNotes"].forEach(id => document.getElementById(id).value = "");
  document.getElementById("rxItems").innerHTML = "";
  addRxItem();
  openModal("prescriptionModal");
}

function addRxItem() {
  const container = document.getElementById("rxItems");
  const div = document.createElement("div");
  div.className = "rx-item-row";
  div.innerHTML = `
    <div class="form-group"><label>Medicine Name</label><input type="text" class="form-control rx-name" placeholder="e.g. Amoxicillin"/></div>
    <div class="form-group"><label>Dosage</label><input type="text" class="form-control rx-dosage" placeholder="e.g. 500mg"/></div>
    <div class="form-group"><label>Frequency</label><input type="text" class="form-control rx-freq" placeholder="e.g. Twice daily"/></div>
    <div class="form-group"><label>Duration</label><input type="text" class="form-control rx-dur" placeholder="e.g. 7 days"/></div>
    <div class="form-group"><label>Route</label><select class="form-control rx-route"><option>oral</option><option>IV</option><option>IM</option><option>topical</option><option>inhaled</option></select></div>
    <div class="form-group"><label>Instructions</label><input type="text" class="form-control rx-instr" placeholder="After meals"/></div>
    <button class="btn-rm-item" onclick="this.parentElement.remove()">x Remove</button>`;
  container.appendChild(div);
}

async function savePrescription() {
  const pid = document.getElementById("rxPatientId").value;
  const items = [];
  document.querySelectorAll("#rxItems .rx-item-row").forEach(row => {
    const name = row.querySelector(".rx-name").value.trim();
    if (name) items.push({
      medicine_name: name,
      dosage: row.querySelector(".rx-dosage").value || null,
      frequency: row.querySelector(".rx-freq").value || null,
      duration: row.querySelector(".rx-dur").value || null,
      route: row.querySelector(".rx-route").value || "oral",
      instructions: row.querySelector(".rx-instr").value || null,
    });
  });
  if (!items.length) { toast("Add at least one medicine.", "error"); return; }
  const payload = { patient_id: parseInt(pid), doctor_name: document.getElementById("rxDoctor").value||null, diagnosis_summary: document.getElementById("rxDiagnosis").value||null, notes: document.getElementById("rxNotes").value||null, items };
  try {
    await post("/prescriptions", payload);
    toast("Prescription created!", "success");
    closeModal("prescriptionModal");
    renderPrescriptions(pid);
    loadDashboard();
  } catch(e) { toast("Failed: " + e.message, "error"); }
}

// -- Medicine AI ---------------------------------------------------------------
async function populatePatientSelects() {
  try {
    const patients = await get("/patients");
    const opts = patients.map(p => `<option value="${p.id}">${p.full_name} (${p.age}y)</option>`).join("");
    ["suggestPatientSelect"].forEach(id => { const el=document.getElementById(id); if(el) el.innerHTML=opts; });
    const riskSel = document.getElementById("riskPatientSelect");
    if(riskSel) riskSel.innerHTML = '<option value="">Select a patient</option>' + opts;
  } catch(e) {}
}

async function getSuggestions() {
  const pid = document.getElementById("suggestPatientSelect").value;
  const symptoms = document.getElementById("suggestSymptoms").value.trim();
  const diagnosis = document.getElementById("suggestDiagnosis").value.trim();
  if (!pid) { toast("Select a patient.", "error"); return; }
  if (!symptoms && !diagnosis) { toast("Enter symptoms or diagnosis.", "error"); return; }
  const btn = document.getElementById("btnGetSuggestions");
  btn.textContent = "Analyzing..."; btn.disabled = true;
  try {
    const r = await post("/suggest", { patient_id: parseInt(pid), symptoms, diagnosis });
    document.getElementById("suggestionCount").textContent = r.suggestions.length + " results";
    if (!r.suggestions.length) {
      document.getElementById("suggestionResults").innerHTML = '<div class="empty-ai"><div class="empty-ai-icon">no results</div><p>No matches. Try broader symptoms.</p></div>';
    } else {
      document.getElementById("suggestionResults").innerHTML = r.suggestions.map(s => {
        const pct = Math.round(s.confidence * 100);
        const col = pct>70?"#10b981":pct>40?"#f59e0b":"#ef4444";
        return `<div class="suggestion-card">
          <div class="sug-top">
            <div><div class="sug-name">${s.medicine_name}</div><div class="sug-class">${s.generic_name||""} - ${s.drug_class||""}</div></div>
            <div style="text-align:right"><span style="font-size:1.1rem;font-weight:800;color:${col}">${pct}%</span><div style="font-size:.68rem;color:#64748b">match</div></div>
          </div>
          <div class="confidence-bar"><div class="confidence-fill" style="width:${pct}%"></div></div>
          <div class="sug-details">
            <div class="sug-detail"><span>Dosage</span>${s.standard_dosage||"�"}</div>
            <div class="sug-detail"><span>Frequency</span>${s.standard_frequency||"�"}</div>
            <div class="sug-detail"><span>Duration</span>${s.standard_duration||"�"}</div>
          </div>
          <div style="font-size:.75rem;color:#64748b;margin-top:6px">Match: ${s.match_reason}</div>
          ${s.warnings.map(w=>`<div class="warn-item">! ${w}</div>`).join("")}
        </div>`;
      }).join("");
    }
    const wb = document.getElementById("suggestionWarnings");
    if (r.warnings.length) { wb.style.display="block"; wb.innerHTML="<strong style='color:#ef4444'>Patient Alerts</strong><br>"+r.warnings.map(w=>`<div class="warn-global">${w}</div>`).join(""); }
    else wb.style.display="none";
  } catch(e) { toast("AI error: "+e.message,"error"); }
  finally { btn.textContent="Get AI Recommendations"; btn.disabled=false; }
}

// -- Risk Analysis -------------------------------------------------------------
async function loadRiskAnalysis(pid) {
  if (!pid) return;
  const c = document.getElementById("riskContent");
  c.innerHTML = "<div class='empty-risk'><p>Computing...</p></div>";
  try { const r = await get("/patients/"+pid+"/risk"); renderRiskDashboard(r, c); }
  catch(e) { c.innerHTML = "<div class='empty-risk'><p>Error: "+e.message+"</p></div>"; }
}

async function loadRiskAnalysisProfile(pid) {
  document.querySelectorAll(".ptab").forEach(b => b.classList.toggle("active", b.dataset.ptab==="risk"));
  state.currentProfileTab = "risk";
  const c = document.getElementById("profileContent");
  c.innerHTML = "<div class='nav-placeholder'>Computing...</div>";
  try { const r = await get("/patients/"+pid+"/risk"); renderRiskDashboard(r, c); }
  catch(e) { c.innerHTML = "<div class='nav-placeholder'>Error: "+e.message+"</div>"; }
}

function renderRiskDashboard(r, container) {
  const col = riskColor(r.overall_level);
  const circ = 2*Math.PI*60;
  const dash = circ*(1-r.overall_score/100);
  const factors = r.factors.map(f=>{
    const fc=riskColor(f.level);
    return `<div class="rf-item"><div class="rf-bar-wrap"><div class="rf-label">${f.factor}</div><div class="rf-detail">${f.detail}</div><div class="rf-bar"><div class="rf-fill" style="width:${Math.min(f.score,100)}%;background:${fc}"></div></div></div><div class="rf-score" style="color:${fc}">${f.score}</div></div>`;
  }).join("");
  container.innerHTML = `<div class="risk-dashboard">
    <div class="risk-score-card">
      <h3 style="font-size:.9rem;font-weight:700">${r.patient_name}</h3>
      <div class="risk-gauge">
        <svg class="risk-circle" width="160" height="160" viewBox="0 0 160 160">
          <circle cx="80" cy="80" r="60" fill="none" stroke="#1d2a45" stroke-width="14"/>
          <circle cx="80" cy="80" r="60" fill="none" stroke="${col}" stroke-width="14" stroke-dasharray="${circ}" stroke-dashoffset="${dash}" stroke-linecap="round" style="transition:stroke-dashoffset 1s"/>
        </svg>
        <div class="risk-num"><div class="risk-score-big" style="color:${col}">${r.overall_score}</div><div style="font-size:.65rem;color:#64748b">/100</div></div>
      </div>
      <div class="risk-level-text" style="color:${col}">${r.overall_level.toUpperCase()} RISK</div>
      <div class="risk-sub-scores">
        <div class="sub-score"><div class="sub-score-val" style="color:#ef4444">${r.cardiovascular_score}</div><div class="sub-score-label">Cardio</div></div>
        <div class="sub-score"><div class="sub-score-val" style="color:#f59e0b">${r.metabolic_score}</div><div class="sub-score-label">Metabolic</div></div>
        <div class="sub-score"><div class="sub-score-val" style="color:#8b5cf6">${r.renal_score}</div><div class="sub-score-label">Renal</div></div>
      </div>
    </div>
    <div class="risk-factors-list"><h3 style="font-size:.9rem;font-weight:700;margin-bottom:14px">Risk Factors</h3>${factors}</div>
    <div class="interactions-section"><h3 style="font-size:.9rem;font-weight:700;margin-bottom:12px">Drug Interactions</h3>${r.drug_interactions.map(i=>`<div class="int-item">${i}</div>`).join("")||"<div class='nav-placeholder'>None detected.</div>"}</div>
    <div class="allergy-section"><h3 style="font-size:.9rem;font-weight:700;margin-bottom:12px">Allergy Risks</h3>${r.allergy_risks.map(a=>`<div class="int-item" style="color:#ef4444">${a}</div>`).join("")||"<div class='nav-placeholder'>None recorded.</div>"}</div>
    <div class="risk-recommendations"><h3 style="font-size:.9rem;font-weight:700;margin-bottom:12px">Recommendations</h3>${r.recommendations.map((rec,i)=>`<div class="rec-item"><span class="rec-icon">${i===0?"!":">"}</span><span>${rec}</span></div>`).join("")}</div>
  </div>`;
}

// -- Medicine DB ---------------------------------------------------------------
let _medTimer;
function searchMedicines(q) { clearTimeout(_medTimer); _medTimer=setTimeout(()=>loadMedicines(q),350); }

async function loadMedicines(q="") {
  const grid = document.getElementById("medicineGrid");
  try {
    const meds = await get("/medicines"+(q?"?q="+encodeURIComponent(q):""));
    grid.innerHTML = meds.length ? meds.map(m=>`<div class="med-card">
      <div class="med-name">${m.name}</div><div class="med-generic">${m.generic_name||""}</div>
      <span class="med-class">${m.drug_class||"General"}</span>
      <div class="med-row"><strong>Indications</strong><br>${m.indications||"�"}</div>
      <div class="med-row"><strong>Dosage</strong> ${m.standard_dosage||"�"} - ${m.standard_frequency||"�"}</div>
      <div class="med-row"><strong>Duration</strong> ${m.standard_duration||"�"}</div>
      ${m.contraindications?`<div class="med-row" style="color:#f59e0b"><strong>Caution:</strong> ${m.contraindications}</div>`:""}
      ${m.requires_monitoring?`<div class="med-row" style="color:#ef4444"><strong>Requires monitoring</strong></div>`:""}
    </div>`).join("") : "<div class='nav-placeholder'>No medicines found.</div>";
  } catch(e) { toast("Error: "+e.message,"error"); }
}

// -- Delete --------------------------------------------------------------------
function confirmDelete(type, id, label) {
  document.getElementById("deleteMsg").textContent = "Delete " + label + "? This cannot be undone.";
  document.getElementById("confirmDeleteBtn").onclick = () => doDelete(type, id);
  openModal("deleteModal");
}

async function doDelete(type, id) {
  const paths = { patient:"/patients/"+id, history:"/history/"+id, prescription:"/prescriptions/"+id };
  try {
    await del(paths[type]);
    toast("Deleted.", "success"); closeModal("deleteModal");
    if (type==="patient") { loadPatients(); loadDashboard(); navigate("patients"); }
    else if (type==="history") renderHistory(state.currentPatientId);
    else renderPrescriptions(state.currentPatientId);
  } catch(e) { toast("Delete failed: "+e.message,"error"); }
}

// -- Init ----------------------------------------------------------------------
document.addEventListener("DOMContentLoaded", () => {
  loadDashboard();
  document.addEventListener("keydown", e => { if(e.key==="Escape") document.querySelectorAll(".modal-overlay").forEach(m=>m.style.display="none"); });
});

