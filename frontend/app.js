const $ = (selector) => document.querySelector(selector);
const output = $('#terminal-output');
const input = $('#command-input');
const runButton = $('#run-button');
const history = [];
let historyIndex = 0;
let toastTimer;

function showToast(message) {
  const toast = $('#toast');
  toast.textContent = message;
  toast.classList.add('show');
  clearTimeout(toastTimer);
  toastTimer = setTimeout(() => toast.classList.remove('show'), 2600);
}
function escapeHTML(value) {
  return String(value).replace(/[&<>"']/g, char => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[char]));
}
function formatResult(value) {
  if (value === null) return '(nil)';
  if (Array.isArray(value)) return value.length ? value.map(item => item === null ? '(nil)' : String(item)).join('\n') : '(empty list)';
  if (typeof value === 'object') return JSON.stringify(value, null, 2);
  return String(value);
}
function addCommand(command, result, ok, elapsed) {
  const row = document.createElement('div');
  row.innerHTML = `<div class="command-line"><span class="prompt">redis&gt;</span>${escapeHTML(command)}</div><div class="result-line ${ok ? '' : 'error'}">${escapeHTML(formatResult(result))}</div><div class="command-meta">${ok ? '✓ executed' : '⚠ command returned an error'} · ${elapsed} ms</div>`;
  output.appendChild(row);
  output.scrollTop = output.scrollHeight;
}
async function refreshState() {
  try {
    const response = await fetch('/api/state');
    if (!response.ok) throw new Error('API unavailable');
    const state = await response.json();
    $('#stat-keys').textContent = state.dbsize;
    $('#stat-status').textContent = 'Online';
    $('#stat-uptime').textContent = formatUptime(state.uptime);
    renderKeys(state.keys || {});
    $('#key-updated').textContent = 'Updated just now';
    $('#key-count-label').textContent = `${Object.keys(state.keys || {}).length} ${Object.keys(state.keys || {}).length === 1 ? 'key' : 'keys'}`;
  } catch (error) {
    $('#stat-status').textContent = 'Offline';
    $('#key-table-body').innerHTML = '<tr><td colspan="3" class="empty-state">Could not connect to the API. Start the backend with <code>uvicorn webapp:app</code>.</td></tr>';
  }
}
function formatUptime(seconds) {
  const s = Math.max(0, Number(seconds) || 0);
  if (s < 60) return `${s}s`;
  if (s < 3600) return `${Math.floor(s/60)}m ${s%60}s`;
  return `${Math.floor(s/3600)}h ${Math.floor((s%3600)/60)}m`;
}
function renderKeys(keys) {
  const tbody = $('#key-table-body');
  const entries = Object.entries(keys);
  if (!entries.length) {
    tbody.innerHTML = '<tr><td colspan="3" class="empty-state">No keys yet.<br>Run <code>SET greeting hello</code> to create your first key.</td></tr>';
    return;
  }
  tbody.innerHTML = entries.sort(([a],[b]) => a.localeCompare(b)).map(([key,value]) => `<tr><td title="${escapeHTML(key)}">${escapeHTML(key)}</td><td class="value-cell" title="${escapeHTML(value)}">${escapeHTML(value)}</td><td><span class="type-pill">string</span></td></tr>`).join('');
}
async function executeCommand(raw) {
  const command = raw.trim();
  if (!command) return;
  history.push(command); historyIndex = history.length;
  input.value = '';
  runButton.disabled = true;
  runButton.querySelector('span:first-child').textContent = 'Running…';
  try {
    const response = await fetch('/api/command', {method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({command})});
    const data = await response.json();
    if (!response.ok) throw new Error(data.detail || 'Request failed');
    addCommand(command, data.result, data.ok, data.elapsed_ms);
    $('#stat-last').textContent = data.command;
    $('#stat-latency').textContent = `${data.elapsed_ms} ms response time`;
    await refreshState();
  } catch (error) {
    addCommand(command, error.message || 'Could not reach the backend.', false, '—');
    showToast(error.message || 'Could not run command. Is the backend running?');
  } finally {
    runButton.disabled = false;
    runButton.querySelector('span:first-child').textContent = 'Run command';
    input.focus();
  }
}
$('#command-form').addEventListener('submit', event => { event.preventDefault(); executeCommand(input.value); });
document.querySelectorAll('[data-command]').forEach(button => button.addEventListener('click', () => { input.value = button.dataset.command; input.focus(); if (button.closest('.quick-list')) executeCommand(input.value); }));
document.querySelectorAll('[data-scroll]').forEach(button => button.addEventListener('click', () => { document.getElementById(button.dataset.scroll).scrollIntoView({behavior:'smooth',block:'start'}); document.querySelectorAll('.nav-item').forEach(item => item.classList.toggle('active', item === button)); }));
$('#clear-terminal').addEventListener('click', () => { output.innerHTML = '<div class="welcome-line"><span class="terminal-check">✓</span> Output cleared. Ready for your next command.</div>'; showToast('Terminal output cleared'); });
$('#refresh-keys').addEventListener('click', refreshState);
$('#refresh-label').addEventListener('click', refreshState);
input.addEventListener('keydown', event => {
  if (event.key === 'ArrowUp') { event.preventDefault(); if (history.length) { historyIndex = Math.max(0, historyIndex - 1); input.value = history[historyIndex] || ''; } }
  if (event.key === 'ArrowDown') { event.preventDefault(); historyIndex = Math.min(history.length, historyIndex + 1); input.value = history[historyIndex] || ''; }
});
refreshState();
