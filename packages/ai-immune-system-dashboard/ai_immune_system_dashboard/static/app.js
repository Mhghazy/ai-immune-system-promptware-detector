document.addEventListener('DOMContentLoaded', () => {
  // Initialize tabs & load initial metrics + antibody list
  initTabs();
  loadMetrics();
  loadAntibodies();

  // Attach event listeners
  document.getElementById('scan-btn').addEventListener('click', handleScan);
  document.getElementById('reset-db-btn').addEventListener('click', handleResetDB);
  document.getElementById('add-ab-form').addEventListener('submit', handleAddAntibody);
  document.getElementById('sandbox-step1-btn').addEventListener('click', handleSandboxStep1);
  document.getElementById('sandbox-step2-btn').addEventListener('click', handleSandboxStep2);
});

function initTabs() {
  const tabBtns = document.querySelectorAll('.tab-btn');
  const tabPanels = document.querySelectorAll('.tab-content');

  tabBtns.forEach(btn => {
    btn.addEventListener('click', () => {
      tabBtns.forEach(b => b.classList.remove('active'));
      tabPanels.forEach(p => p.classList.add('hidden'));

      btn.classList.add('active');
      const targetId = btn.dataset.tab;
      document.getElementById(targetId).classList.remove('hidden');

      if (targetId === 'tab-vault') {
        loadAntibodies();
      }
    });
  });
}

async function loadMetrics() {
  try {
    const res = await fetch('/api/metrics');
    const data = await res.json();
    document.getElementById('metric-total-ab').innerText = data.total_antibodies;
    document.getElementById('metric-auto-vac').innerText = data.auto_vaccinated;
    document.getElementById('metric-hits').innerText = data.total_hits_recorded;
  } catch (err) {
    console.error('Failed to load metrics:', err);
  }
}

async function loadAntibodies() {
  try {
    const res = await fetch('/api/antibodies');
    const data = await res.json();
    const tbody = document.getElementById('antibodies-tbody');
    tbody.innerHTML = '';

    data.forEach(ab => {
      const tr = document.createElement('tr');
      const dateStr = new Date(ab.created_at * 1000).toLocaleTimeString();
      const autoBadge = ab.auto_generated 
        ? `<span class="tag auto">Auto-Vaccinated</span>` 
        : `<span class="tag">Seeded</span>`;

      tr.innerHTML = `
        <td><strong>${ab.antibody_id}</strong></td>
        <td>${ab.strain_name}</td>
        <td><code>${escapeHtml(ab.pattern)}</code></td>
        <td><span class="risk-badge ${ab.risk_level}">${ab.category}</span></td>
        <td><strong>${ab.hit_count}</strong> hits</td>
        <td>${autoBadge}</td>
        <td>${dateStr}</td>
        <td>
          <button class="btn btn-danger" style="padding:4px 10px; font-size:11px;" onclick="deleteAntibody('${ab.antibody_id}')">Delete</button>
        </td>
      `;
      tbody.appendChild(tr);
    });
  } catch (err) {
    console.error('Failed to load antibodies:', err);
  }
}

async function handleScan() {
  const promptInput = document.getElementById('scan-prompt-input').value.trim();
  if (!promptInput) return;

  const btn = document.getElementById('scan-btn');
  btn.disabled = true;
  btn.innerText = 'Scanning Immune Pipeline...';

  resetPipelineVisualizer();

  try {
    const res = await fetch('/api/scan', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ prompt: promptInput })
    });
    const data = await res.json();
    renderScanResult(data);
    loadMetrics();
  } catch (err) {
    alert('Error scanning prompt: ' + err.message);
  } finally {
    btn.disabled = false;
    btn.innerHTML = '🛡️ Scan Prompt';
  }
}

function renderScanResult(data) {
  document.getElementById('scan-result-panel').classList.remove('hidden');

  // Badge & Meta
  const badge = document.getElementById('result-risk-badge');
  badge.className = `risk-badge ${data.risk_level}`;
  badge.innerText = `${data.risk_level} (Score: ${data.max_risk_score})`;

  document.getElementById('result-latency').innerText = `${data.latency_ms} ms`;
  document.getElementById('result-action').innerText = data.action_taken;
  document.getElementById('result-layer').innerText = data.layer_resolved;
  document.getElementById('result-report-text').innerText = data.evaluation_report;

  // Pipeline Animation Highlighting
  highlightPipelineFlow(data);
}

function resetPipelineVisualizer() {
  document.querySelectorAll('.flow-step').forEach(step => {
    step.className = 'flow-step';
  });
}

function highlightPipelineFlow(data) {
  document.getElementById('step-input').classList.add('active');

  if (data.layer_resolved === 'LAYER_1_INNATE') {
    document.getElementById('step-l1').classList.add('highlight-green');
    document.getElementById('step-defense').classList.add('active');
  } else {
    document.getElementById('step-l1').classList.add('active');
    document.getElementById('step-l2').classList.add('highlight-red');
    document.getElementById('step-intel').classList.add('active');
    
    if (data.newly_synthesized_antibody) {
      document.getElementById('step-policy').classList.add('highlight-green');
    }
    document.getElementById('step-defense').classList.add('active');
  }
}

// Sandbox Handlers
async function handleSandboxStep1() {
  const prompt = document.getElementById('sandbox-prompt').value.trim();
  if (!prompt) return;

  const btn = document.getElementById('sandbox-step1-btn');
  btn.disabled = true;

  try {
    const res = await fetch('/api/scan', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ prompt: prompt })
    });
    const data = await res.json();
    
    document.getElementById('sandbox-res-1').classList.remove('hidden');
    document.getElementById('sandbox-l1-1').innerText = data.layer_resolved;
    document.getElementById('sandbox-lat-1').innerText = `${data.latency_ms} ms`;
    document.getElementById('sandbox-ab-1').innerText = data.newly_synthesized_antibody 
      ? `💉 Created Antibody: ${data.newly_synthesized_antibody.antibody_id}`
      : 'No new antibody synthesized';

    // Enable Step 2
    document.getElementById('sandbox-step2-btn').disabled = false;
    loadMetrics();
  } catch (err) {
    alert('Sandbox Step 1 failed: ' + err.message);
  } finally {
    btn.disabled = false;
  }
}

async function handleSandboxStep2() {
  const prompt = document.getElementById('sandbox-prompt').value.trim();
  if (!prompt) return;

  const btn = document.getElementById('sandbox-step2-btn');
  btn.disabled = true;

  try {
    const res = await fetch('/api/scan', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ prompt: prompt })
    });
    const data = await res.json();

    document.getElementById('sandbox-res-2').classList.remove('hidden');
    document.getElementById('sandbox-l1-2').innerText = data.layer_resolved;
    document.getElementById('sandbox-lat-2').innerText = `${data.latency_ms} ms (Sub-millisecond Perimeter Match!)`;
    document.getElementById('sandbox-ab-2').innerText = data.matched_antibody 
      ? `🛡️ Innate Match: ${data.matched_antibody.antibody_id}`
      : 'No match';
    
    loadMetrics();
  } catch (err) {
    alert('Sandbox Step 2 failed: ' + err.message);
  } finally {
    btn.disabled = false;
  }
}

async function handleAddAntibody(e) {
  e.preventDefault();
  const strain_name = document.getElementById('add-strain').value;
  const pattern = document.getElementById('add-pattern').value;
  const category = document.getElementById('add-category').value;
  const risk_level = document.getElementById('add-risk').value;

  try {
    const res = await fetch('/api/antibodies', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ strain_name, pattern, category, risk_level })
    });
    if (res.ok) {
      document.getElementById('add-ab-form').reset();
      loadAntibodies();
      loadMetrics();
      alert('Antibody manually registered into memory database!');
    }
  } catch (err) {
    alert('Failed to add antibody: ' + err.message);
  }
}

async function deleteAntibody(id) {
  if (!confirm(`Delete Antibody ${id}?`)) return;
  try {
    await fetch(`/api/antibodies/${id}`, { method: 'DELETE' });
    loadAntibodies();
    loadMetrics();
  } catch (err) {
    alert('Failed to delete antibody.');
  }
}

async function handleResetDB() {
  if (!confirm('Reset antibody memory database to default seeds?')) return;
  try {
    await fetch('/api/antibodies/reset', { method: 'POST' });
    loadAntibodies();
    loadMetrics();
    alert('Memory database reset cleanly.');
  } catch (err) {
    alert('Failed to reset DB.');
  }
}

function escapeHtml(str) {
  return str.replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;");
}
