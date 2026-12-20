import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DATA_FILE = ROOT / "data" / "jira_backlog.json"
OUT_HTML = ROOT / "jira_simulator" / "index.html"

TEMPLATE = r"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8"/>
<meta name="viewport" content="width=device-width, initial-scale=1"/>
<title>Jira Workflow Demonstration Simulator — ShopEase (SHOP)</title>
<style>
  :root {
    --blue:#0052cc; --blue-dark:#0747a6; --blue-soft:#deebff;
    --bg:#f4f5f7; --surface:#ffffff; --ink:#172b4d; --muted:#5e6c84;
    --border:#dfe1e6; --green:#00875a; --green-bg:#e3fcef;
    --orange:#ff8b00; --orange-bg:#fffae6; --purple:#6554c0; --purple-bg:#eae6ff;
    --red:#de350b; --red-bg:#ffebe6; --teal:#00a3bf; --teal-bg:#e6fcff;
  }
  * { box-sizing:border-box; }
  body { margin:0; font-family:'Segoe UI',-apple-system,BlinkMacSystemFont,Roboto,sans-serif; background:#ffffff; color:var(--ink); font-size:14px; }
  .banner { background:#fff7d6; border-bottom:1px solid #ffe380; color:#5e4200; font-size:12px; padding:5px 18px; text-align:center; }
  .topbar { height:54px; background:#fff; border-bottom:1px solid var(--border); display:flex; align-items:center; justify-content:space-between; padding:0 18px; position:sticky; top:0; z-index:20; }
  .brand { display:flex; align-items:center; gap:10px; font-weight:700; font-size:16px; color:var(--blue-dark); }
  .logo { width:26px; height:26px; border-radius:6px; background:linear-gradient(135deg,#2684ff,#0052cc); display:grid; place-items:center; color:#fff; font-size:14px; font-weight:900; }
  .nav-tabs { display:flex; gap:6px; }
  .nav-tab { border:none; background:transparent; padding:8px 13px; border-radius:4px; cursor:pointer; font-weight:600; color:#42526e; font-size:13px; }
  .nav-tab:hover { background:#ebecf0; }
  .nav-tab.active { color:var(--blue); background:var(--blue-soft); }
  .btn { border:none; border-radius:4px; padding:7px 14px; font-weight:600; font-size:13px; cursor:pointer; }
  .btn-primary { background:var(--blue); color:#fff; }
  .btn-primary:hover { background:var(--blue-dark); }
  .btn-ghost { background:#f4f5f7; color:var(--ink); border:1px solid var(--border); }
  .btn-ghost:hover { background:#ebecf0; }
  .layout { display:flex; min-height:calc(100vh - 82px); }
  .sidebar { width:228px; background:#fafbfc; border-right:1px solid var(--border); padding:18px 12px; flex-shrink:0; }
  .proj-head { display:flex; align-items:center; gap:10px; padding:6px 8px 16px; border-bottom:1px solid var(--border); margin-bottom:12px; }
  .proj-avatar { width:34px; height:34px; border-radius:6px; background:#0052cc; color:#fff; font-weight:800; display:grid; place-items:center; font-size:13px; }
  .proj-meta h2 { margin:0; font-size:14px; }
  .proj-meta p { margin:2px 0 0; font-size:11px; color:var(--muted); }
  .side-lbl { font-size:11px; font-weight:700; text-transform:uppercase; color:var(--muted); letter-spacing:.05em; padding:8px 10px 4px; }
  .side-item { width:100%; text-align:left; border:none; background:transparent; padding:8px 10px; border-radius:4px; cursor:pointer; color:#42526e; font-size:13px; display:flex; justify-content:space-between; align-items:center; margin-bottom:2px; }
  .side-item:hover { background:#ebecf0; }
  .side-item.active { background:var(--blue-soft); color:var(--blue); font-weight:600; }
  .main { flex:1; padding:22px 26px; overflow-x:auto; background:#fff; }
  .crumb { font-size:12px; color:var(--muted); margin-bottom:4px; }
  .page-head { display:flex; justify-content:space-between; align-items:flex-end; flex-wrap:wrap; gap:12px; margin-bottom:18px; }
  .page-head h1 { margin:0; font-size:23px; }
  .sprint-badge { background:#e3fcef; color:#006644; font-size:11px; font-weight:700; padding:3px 8px; border-radius:3px; margin-left:8px; vertical-align:middle; }
  .toolbar { display:flex; align-items:center; gap:10px; flex-wrap:wrap; margin-bottom:16px; }
  .search { border:1px solid var(--border); border-radius:4px; padding:7px 10px; min-width:210px; font-size:13px; }
  .avatar-stack { display:flex; align-items:center; gap:4px; }
  .avatar { width:28px; height:28px; border-radius:50%; color:#fff; font-size:11px; font-weight:700; display:grid; place-items:center; border:2px solid #fff; cursor:pointer; }
  .avatar.sel { box-shadow:0 0 0 2px var(--blue); }
  .board { display:grid; grid-template-columns:repeat(5, minmax(215px, 1fr)); gap:12px; align-items:start; }
  .col { background:var(--bg); border-radius:6px; padding:10px; min-height:460px; }
  .col.drag-over { background:#deebff; outline:2px dashed #2684ff; }
  .col-head { display:flex; justify-content:space-between; align-items:center; font-size:11px; font-weight:700; color:var(--muted); letter-spacing:.05em; padding:2px 4px 10px; }
  .col-count { background:#dfe1e6; color:#172b4d; padding:1px 6px; border-radius:999px; font-size:11px; }
  .card { background:#fff; border-radius:4px; padding:11px; margin-bottom:9px; box-shadow:0 1px 2px rgba(9,30,66,.16); cursor:grab; border:1px solid transparent; transition:transform .08s, box-shadow .12s; }
  .card:hover { background:#fafbfc; border-color:#c1c7d0; }
  .card-title { font-size:13px; font-weight:500; color:var(--ink); margin-bottom:8px; line-height:1.35; }
  .card-tags { display:flex; flex-wrap:wrap; gap:4px; margin-bottom:8px; }
  .tag { font-size:10px; font-weight:700; padding:2px 6px; border-radius:3px; text-transform:uppercase; }
  .card-foot { display:flex; justify-content:space-between; align-items:center; }
  .key-row { display:flex; align-items:center; gap:5px; font-size:11px; color:var(--muted); font-weight:600; }
  .type-dot { width:14px; height:14px; border-radius:3px; color:#fff; font-size:9px; font-weight:800; display:inline-grid; place-items:center; }
  .sp-badge { background:#ebecf0; color:#172b4d; font-size:11px; font-weight:700; padding:1px 7px; border-radius:999px; }
  .prio { font-size:11px; font-weight:700; }
  .prio-Highest { color:#bf2600; } .prio-High { color:#de350b; } .prio-Medium { color:#ff8b00; } .prio-Low { color:#0065ff; }
  .sprint-group { border:1px solid var(--border); border-radius:6px; margin-bottom:16px; overflow:hidden; }
  .sprint-group-head { background:#f4f5f7; padding:10px 14px; display:flex; justify-content:space-between; align-items:center; font-weight:700; }
  .bl-row { display:grid; grid-template-columns:76px 76px 1fr 120px 100px 64px 120px; gap:10px; align-items:center; padding:9px 14px; border-top:1px solid var(--border); cursor:pointer; font-size:13px; }
  .bl-row:hover { background:#f4f5f7; }
  .status-pill { display:inline-block; padding:2px 8px; border-radius:3px; font-size:10px; font-weight:800; text-transform:uppercase; }
  .st-ToDo { background:#dfe1e6; color:#42526e; }
  .st-InProgress { background:#deebff; color:#0747a6; }
  .st-InReview { background:#eae6ff; color:#403294; }
  .st-QATesting { background:#fffae6; color:#974f0c; }
  .st-Done { background:#e3fcef; color:#006644; }
  .jql-box { display:flex; gap:8px; margin-bottom:10px; }
  .jql-input { flex:1; border:2px solid #0052cc; border-radius:4px; padding:9px 12px; font-family:Consolas,monospace; font-size:13px; }
  .jql-chips { display:flex; flex-wrap:wrap; gap:6px; margin-bottom:14px; }
  .chip { background:#f4f5f7; border:1px solid var(--border); padding:4px 10px; border-radius:999px; font-size:12px; cursor:pointer; font-family:Consolas,monospace; }
  .chip:hover { background:var(--blue-soft); border-color:#4c9aff; color:var(--blue-dark); }
  table { width:100%; border-collapse:collapse; font-size:13px; }
  th, td { text-align:left; padding:9px 10px; border-bottom:1px solid var(--border); }
  th { background:#fafbfc; color:var(--muted); font-size:11px; text-transform:uppercase; letter-spacing:.04em; }
  tr.issue-tr { cursor:pointer; }
  tr.issue-tr:hover { background:#f4f5f7; }
  .kpi-grid { display:grid; grid-template-columns:repeat(4,1fr); gap:14px; margin-bottom:18px; }
  .kpi { border:1px solid var(--border); border-radius:8px; padding:14px 16px; background:#fafbfc; }
  .kpi .lbl { font-size:11px; text-transform:uppercase; color:var(--muted); font-weight:700; }
  .kpi .val { font-size:26px; font-weight:800; margin-top:4px; color:var(--ink); }
  .report-grid { display:grid; grid-template-columns:1fr 1fr; gap:16px; }
  .chart-card { border:1px solid var(--border); border-radius:8px; padding:14px; background:#fff; }
  .chart-card h3 { margin:0 0 10px; font-size:15px; }
  .chart-card img { width:100%; display:block; border-radius:4px; }
  .chart-card.full { grid-column:1 / -1; }
  .modal-bg { position:fixed; inset:0; background:rgba(9,30,66,.54); display:none; align-items:center; justify-content:center; padding:20px; z-index:100; }
  .modal-bg.open { display:flex; }
  .modal { background:#fff; width:min(820px, 100%); max-height:90vh; overflow:auto; border-radius:8px; box-shadow:0 12px 36px rgba(9,30,66,.28); padding:22px 26px; }
  .modal-top { display:flex; justify-content:space-between; align-items:center; margin-bottom:12px; }
  .modal-grid { display:grid; grid-template-columns:1.5fr 1fr; gap:22px; }
  .meta-box { background:#fafbfc; border:1px solid var(--border); border-radius:6px; padding:14px; }
  .meta-row { display:flex; justify-content:space-between; align-items:center; margin-bottom:10px; font-size:13px; }
  .meta-row label { color:var(--muted); font-weight:600; }
  select.status-sel { border:1px solid var(--border); border-radius:4px; padding:5px 8px; font-weight:600; color:var(--ink); }
  .comment { border:1px solid var(--border); border-radius:6px; padding:9px 11px; margin-bottom:8px; background:#fafbfc; font-size:13px; }
  .comment-meta { font-size:11px; color:var(--muted); margin-bottom:3px; }
  .hidden { display:none !important; }
  .epic-grid { display:grid; grid-template-columns:repeat(2,1fr); gap:14px; margin-bottom:20px; }
  .epic-card { border:1px solid var(--border); border-left:5px solid var(--purple); border-radius:6px; padding:14px; background:#fff; }
  .prog { height:8px; background:#dfe1e6; border-radius:999px; overflow:hidden; margin-top:8px; }
  .prog > div { height:100%; background:#00875a; }
</style>
</head>
<body>
<div class="banner">Offline Interactive <strong>Jira Workflow Demonstration Simulator</strong> for Academic Case Study (CO5) &bull; Import <code>data/jira_import_issues.csv</code> into Atlassian Jira Cloud to reproduce live.</div>
<header class="topbar">
  <div class="brand">
    <div class="logo">J</div>
    <span>Jira Software <span style="font-weight:400;color:#5e6c84;">| Case Study Demo</span></span>
  </div>
  <nav class="nav-tabs">
    <button class="nav-tab active" data-view="board">Active Sprint</button>
    <button class="nav-tab" data-view="backlog">Backlog &amp; Epics</button>
    <button class="nav-tab" data-view="jql">Issues &amp; JQL</button>
    <button class="nav-tab" data-view="reports">Reports</button>
  </nav>
  <button class="btn btn-primary" id="btnReset">Reset Demo State</button>
</header>

<div class="layout">
  <aside class="sidebar">
    <div class="proj-head">
      <div class="proj-avatar">SH</div>
      <div class="proj-meta">
        <h2 id="projName">ShopEase</h2>
        <p>Software project &bull; Scrum</p>
      </div>
    </div>
    <div class="side-lbl">Planning</div>
    <button class="side-item" data-view="backlog"><span>Backlog &amp; Epics</span><span id="cntBacklog" class="col-count">0</span></button>
    <button class="side-item active" data-view="board"><span>Active Sprint Board</span><span id="cntSprint" class="col-count">0</span></button>
    <div class="side-lbl">Tracking</div>
    <button class="side-item" data-view="jql"><span>All Issues &amp; Bugs</span><span id="cntAll" class="col-count">0</span></button>
    <button class="side-item" data-view="reports"><span>Agile Reports</span></button>
    <div class="side-lbl">Team Roster</div>
    <div id="teamRoster" style="padding:4px 8px;font-size:12px;color:#42526e;line-height:1.8;"></div>
  </aside>

  <main class="main">
    <!-- BOARD VIEW -->
    <section id="view-board">
      <div class="crumb">Projects / ShopEase E-Commerce Platform (SHOP) / Sprint 2</div>
      <div class="page-head">
        <div>
          <h1>Sprint 2 — Cart, Checkout &amp; QA <span class="sprint-badge">ACTIVE</span></h1>
          <div style="font-size:13px;color:#5e6c84;margin-top:4px;">Goal: Complete shopping cart, checkout validation, order confirmation, and Selenium regression suite. (Drag cards across columns to transition status.)</div>
        </div>
      </div>
      <div class="toolbar">
        <input id="boardSearch" class="search" placeholder="Search issues on board..."/>
        <select id="epicFilter" class="search" style="min-width:190px;"><option value="">All Epics</option></select>
        <div class="avatar-stack" id="avatarFilters"></div>
        <button class="btn btn-ghost" id="clearBoardFilters">Clear Filters</button>
      </div>
      <div class="board" id="boardColumns"></div>
    </section>

    <!-- BACKLOG VIEW -->
    <section id="view-backlog" class="hidden">
      <div class="crumb">Projects / ShopEase (SHOP) / Backlog &amp; Epics</div>
      <div class="page-head">
        <h1>Backlog &amp; Epic Progress</h1>
      </div>
      <div class="epic-grid" id="epicCards"></div>
      <div id="sprintGroups"></div>
    </section>

    <!-- JQL VIEW -->
    <section id="view-jql" class="hidden">
      <div class="crumb">Projects / ShopEase (SHOP) / Issue Navigator</div>
      <div class="page-head">
        <h1>Issues &amp; JQL Query Navigator</h1>
      </div>
      <div class="jql-box">
        <input id="jqlInput" class="jql-input" value='project = SHOP ORDER BY priority DESC'/>
        <button class="btn btn-primary" id="btnRunJql">Run JQL</button>
      </div>
      <div class="jql-chips" id="jqlChips"></div>
      <div id="jqlMeta" style="font-size:12px;color:#5e6c84;margin-bottom:10px;"></div>
      <table>
        <thead>
          <tr><th>Key</th><th>Type</th><th>Summary</th><th>Epic</th><th>Sprint</th><th>Status</th><th>Priority</th><th>Assignee</th><th>SP</th></tr>
        </thead>
        <tbody id="jqlRows"></tbody>
      </table>
    </section>

    <!-- REPORTS VIEW -->
    <section id="view-reports" class="hidden">
      <div class="crumb">Projects / ShopEase (SHOP) / Reports &amp; Agile Metrics</div>
      <div class="page-head">
        <h1>Agile Reports &amp; QA Dashboard</h1>
      </div>
      <div class="kpi-grid" id="reportKpis"></div>
      <div class="report-grid">
        <div class="chart-card">
          <h3>Sprint 2 Burndown Chart</h3>
          <img src="../charts/sprint_burndown.png" alt="Sprint 2 Burndown Chart"/>
        </div>
        <div class="chart-card">
          <h3>Team Velocity Chart</h3>
          <img src="../charts/velocity_chart.png" alt="Team Velocity Chart"/>
        </div>
        <div class="chart-card full">
          <h3>Issue Distribution by Type, Workflow Status &amp; Priority</h3>
          <img src="../charts/issue_breakdown.png" alt="Issue Breakdown Chart"/>
        </div>
      </div>
    </section>
  </main>
</div>

<!-- ISSUE DETAIL MODAL -->
<div class="modal-bg" id="issueModal">
  <div class="modal">
    <div class="modal-top">
      <div id="mKey" style="font-weight:700;color:#5e6c84;"></div>
      <button class="btn btn-ghost" id="mClose">Close</button>
    </div>
    <h2 id="mSummary" style="margin:0 0 14px;font-size:20px;"></h2>
    <div class="modal-grid">
      <div>
        <div style="font-size:12px;font-weight:700;color:#5e6c84;text-transform:uppercase;margin-bottom:4px;">Description</div>
        <div id="mDesc" style="white-space:pre-line;line-height:1.5;margin-bottom:14px;"></div>
        <div style="font-size:12px;font-weight:700;color:#5e6c84;text-transform:uppercase;margin-bottom:4px;">Acceptance Criteria</div>
        <ul id="mAc" style="margin:0 0 16px;padding-left:18px;line-height:1.5;"></ul>
        <div style="font-size:12px;font-weight:700;color:#5e6c84;text-transform:uppercase;margin-bottom:6px;">Activity &amp; Comments</div>
        <div id="mComments"></div>
        <div style="display:flex;gap:8px;margin-top:8px;">
          <input id="newComment" class="search" style="flex:1;" placeholder="Add a comment..."/>
          <button class="btn btn-primary" id="btnAddComment">Post</button>
        </div>
      </div>
      <div class="meta-box">
        <div class="meta-row"><label>Status</label><select id="mStatus" class="status-sel"></select></div>
        <div class="meta-row"><label>Type</label><span id="mType"></span></div>
        <div class="meta-row"><label>Priority</label><span id="mPriority"></span></div>
        <div class="meta-row"><label>Story Points</label><span id="mSp" class="sp-badge"></span></div>
        <div class="meta-row"><label>Epic Link</label><span id="mEpic"></span></div>
        <div class="meta-row"><label>Sprint</label><span id="mSprint"></span></div>
        <div class="meta-row"><label>Assignee</label><span id="mAssignee"></span></div>
        <div class="meta-row"><label>Reporter</label><span id="mReporter"></span></div>
        <div class="meta-row"><label>Component</label><span id="mComponent"></span></div>
        <div class="meta-row"><label>Environment</label><span id="mEnv"></span></div>
        <div class="meta-row"><label>Resolution</label><span id="mRes"></span></div>
      </div>
    </div>
  </div>
</div>

<script>
const INITIAL_DATA = __DATA_JSON__;
let DATA = JSON.parse(JSON.stringify(INITIAL_DATA));
let activeAssignee = '';
let selectedIssueKey = null;

const TYPE_META = {
  Epic: { icon: 'E', bg: '#6554c0', label: 'EPIC' },
  Story: { icon: 'S', bg: '#00875a', label: 'STORY' },
  Task: { icon: 'T', bg: '#0052cc', label: 'TASK' },
  Subtask: { icon: 's', bg: '#00a3bf', label: 'SUBTASK' },
  Bug: { icon: 'B', bg: '#de350b', label: 'BUG' }
};

const SAMPLE_JQL = [
  'project = SHOP ORDER BY priority DESC',
  'type = Bug',
  'type = Bug AND status != Done',
  'sprint = "Sprint 2" AND status = "QA Testing"',
  'epic = SHOP-3',
  'assignee = "Sneha Verma"',
  'priority = Highest'
];

function teamMap() {
  const m = {};
  DATA.project.team.forEach(t => m[t.name] = t);
  return m;
}
function statusClass(s) { return 'st-' + s.replace(/\s+/g, ''); }
function esc(s) { return String(s || '').replace(/[&<>"']/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c])); }
function typeBadge(t) {
  const m = TYPE_META[t] || { icon:'?', bg:'#5e6c84' };
  return `<span class="type-dot" style="background:${m.bg}" title="${esc(t)}">${m.icon}</span>`;
}
function epicSummary(k) {
  const e = DATA.issues.find(i => i.key === k);
  return e ? e.summary : k;
}

function switchView(view) {
  document.querySelectorAll('main > section').forEach(s => s.classList.add('hidden'));
  document.getElementById('view-' + view).classList.remove('hidden');
  document.querySelectorAll('[data-view]').forEach(b => b.classList.toggle('active', b.dataset.view === view));
  if (view === 'board') renderBoard();
  if (view === 'backlog') renderBacklog();
  if (view === 'jql') runJql();
  if (view === 'reports') renderReports();
}

function initSidebarAndFilters() {
  const tm = DATA.project.team;
  document.getElementById('teamRoster').innerHTML = tm.map(t =>
    `<div style="display:flex;align-items:center;gap:6px;margin-bottom:3px;"><span class="avatar" style="width:20px;height:20px;font-size:9px;background:${t.color};border:none;">${t.avatar}</span><span>${esc(t.name)}</span></div>`
  ).join('');
  document.getElementById('avatarFilters').innerHTML = tm.map(t =>
    `<span class="avatar" data-name="${esc(t.name)}" title="${esc(t.name)} (${esc(t.role)})" style="background:${t.color}">${t.avatar}</span>`
  ).join('');
  document.querySelectorAll('#avatarFilters .avatar').forEach(el => {
    el.addEventListener('click', () => {
      activeAssignee = activeAssignee === el.dataset.name ? '' : el.dataset.name;
      document.querySelectorAll('#avatarFilters .avatar').forEach(a => a.classList.toggle('sel', a.dataset.name === activeAssignee));
      renderBoard();
    });
  });

  const epics = DATA.issues.filter(i => i.type === 'Epic');
  const sel = document.getElementById('epicFilter');
  sel.innerHTML = '<option value="">All Epics</option>' + epics.map(e => `<option value="${e.key}">${e.key}: ${esc(e.summary)}</option>`).join('');

  document.getElementById('jqlChips').innerHTML = SAMPLE_JQL.map(q =>
    `<button class="chip" data-q='${q.replace(/'/g,"&#39;")}'>${esc(q)}</button>`
  ).join('');
  document.querySelectorAll('.chip').forEach(ch => ch.addEventListener('click', () => {
    document.getElementById('jqlInput').value = ch.dataset.q;
    runJql();
  }));
}

function updateCounts() {
  document.getElementById('cntSprint').textContent = DATA.issues.filter(i => i.sprint === 'Sprint 2' && i.type !== 'Epic').length;
  document.getElementById('cntBacklog').textContent = DATA.issues.filter(i => i.sprint === 'Backlog').length;
  document.getElementById('cntAll').textContent = DATA.issues.length;
}

function renderBoard() {
  updateCounts();
  const q = document.getElementById('boardSearch').value.trim().toLowerCase();
  const epic = document.getElementById('epicFilter').value;
  const tm = teamMap();
  const sprintIssues = DATA.issues.filter(i => i.sprint === 'Sprint 2' && i.type !== 'Epic').filter(i => {
    if (q && !(i.key + ' ' + i.summary + ' ' + i.labels.join(' ')).toLowerCase().includes(q)) return false;
    if (epic && i.epic !== epic) return false;
    if (activeAssignee && i.assignee !== activeAssignee) return false;
    return true;
  });

  document.getElementById('boardColumns').innerHTML = DATA.workflow.map(col => {
    const cards = sprintIssues.filter(i => i.status === col.id);
    return `<div class="col" data-status="${esc(col.id)}">
      <div class="col-head"><span>${esc(col.label)}</span><span class="col-count">${cards.length}</span></div>
      ${cards.map(c => {
        const person = tm[c.assignee] || { avatar:'?', color:'#5e6c84' };
        const epicTag = c.epic ? `<span class="tag" style="background:#eae6ff;color:#403294">${esc(c.epic)}</span>` : '';
        const bugTag = c.type === 'Bug' ? `<span class="tag" style="background:#ffebe6;color:#bf2600">BUG</span>` : '';
        return `<div class="card" draggable="true" data-key="${esc(c.key)}">
          <div class="card-title">${esc(c.summary)}</div>
          <div class="card-tags">${epicTag}${bugTag}</div>
          <div class="card-foot">
            <div class="key-row">${typeBadge(c.type)}<span>${esc(c.key)}</span></div>
            <div style="display:flex;align-items:center;gap:6px;">
              <span class="prio prio-${esc(c.priority)}" title="Priority: ${esc(c.priority)}">${c.priority === 'Highest' ? '▲▲' : c.priority === 'High' ? '▲' : c.priority === 'Medium' ? '●' : '▼'}</span>
              ${c.story_points ? `<span class="sp-badge">${c.story_points}</span>` : ''}
              <span class="avatar" style="width:22px;height:22px;font-size:9px;background:${person.color};border:none;" title="${esc(c.assignee)}">${person.avatar}</span>
            </div>
          </div>
        </div>`;
      }).join('')}
    </div>`;
  }).join('');

  document.querySelectorAll('.card').forEach(card => {
    card.addEventListener('click', () => openIssue(card.dataset.key));
    card.addEventListener('dragstart', e => e.dataTransfer.setData('text/plain', card.dataset.key));
  });
  document.querySelectorAll('.col').forEach(col => {
    col.addEventListener('dragover', e => { e.preventDefault(); col.classList.add('drag-over'); });
    col.addEventListener('dragleave', () => col.classList.remove('drag-over'));
    col.addEventListener('drop', e => {
      e.preventDefault();
      col.classList.remove('drag-over');
      const key = e.dataTransfer.getData('text/plain');
      const item = DATA.issues.find(i => i.key === key);
      if (item && item.status !== col.dataset.status) {
        item.status = col.dataset.status;
        if (item.status === 'Done' && !item.resolution) item.resolution = 'Done';
        renderBoard();
      }
    });
  });
}

function renderBacklog() {
  const epics = DATA.issues.filter(i => i.type === 'Epic');
  document.getElementById('epicCards').innerHTML = epics.map(ep => {
    const kids = DATA.issues.filter(i => i.epic === ep.key);
    const done = kids.filter(i => i.status === 'Done').length;
    const pct = kids.length ? Math.round((done / kids.length) * 100) : 0;
    return `<div class="epic-card">
      <div style="display:flex;justify-content:space-between;"><strong>${esc(ep.key)}</strong><span class="status-pill ${statusClass(ep.status)}">${esc(ep.status)}</span></div>
      <div style="font-weight:700;margin:6px 0 4px;">${esc(ep.summary)}</div>
      <div style="font-size:12px;color:#5e6c84;">${done}/${kids.length} child issues done (${pct}%)</div>
      <div class="prog"><div style="width:${pct}%"></div></div>
    </div>`;
  }).join('');

  const groups = ['Sprint 2', 'Sprint 1', 'Backlog'];
  document.getElementById('sprintGroups').innerHTML = groups.map(spId => {
    const sp = DATA.sprints.find(s => s.id === spId);
    const items = DATA.issues.filter(i => i.sprint === spId && i.type !== 'Epic');
    const totalSp = items.reduce((a, b) => a + (Number(b.story_points) || 0), 0);
    return `<div class="sprint-group">
      <div class="sprint-group-head">
        <span>${esc(sp.name)} <span style="font-weight:400;color:#5e6c84;font-size:12px;">(${items.length} issues &bull; ${totalSp} SP)</span></span>
        <span class="status-pill ${sp.status === 'Active' ? 'st-InProgress' : sp.status === 'Closed' ? 'st-Done' : 'st-ToDo'}">${esc(sp.status)}</span>
      </div>
      ${items.map(i => `<div class="bl-row" data-key="${esc(i.key)}">
        <span>${typeBadge(i.type)} <strong>${esc(i.key)}</strong></span>
        <span class="prio prio-${esc(i.priority)}">${esc(i.priority)}</span>
        <span>${esc(i.summary)}</span>
        <span style="font-size:11px;color:#403294;font-weight:700;">${esc(i.epic || '-')}</span>
        <span><span class="status-pill ${statusClass(i.status)}">${esc(i.status)}</span></span>
        <span><span class="sp-badge">${i.story_points || '-'}</span></span>
        <span style="font-size:12px;color:#5e6c84;">${esc(i.assignee)}</span>
      </div>`).join('')}
    </div>`;
  }).join('');
  document.querySelectorAll('.bl-row').forEach(r => r.addEventListener('click', () => openIssue(r.dataset.key)));
}

function runJql() {
  const raw = document.getElementById('jqlInput').value.trim();
  const orderSplit = raw.split(/\s+ORDER\s+BY\s+/i);
  const wherePart = orderSplit[0].trim();
  const orderPart = orderSplit[1] ? orderSplit[1].trim() : '';

  let filtered = DATA.issues.slice();
  if (wherePart) {
    const clauses = wherePart.split(/\s+AND\s+/i);
    clauses.forEach(cl => {
      const m = cl.trim().match(/^(\w+)\s*(=|!=)\s*(?:"([^"]+)"|'([^']+)'|(\S+))$/);
      if (!m) return;
      const field = m[1].toLowerCase();
      const op = m[2];
      const val = (m[3] || m[4] || m[5] || '').toLowerCase();
      if (field === 'project') return;
      filtered = filtered.filter(item => {
        let actual = '';
        if (field === 'type' || field === 'issuetype') actual = item.type;
        else if (field === 'status') actual = item.status;
        else if (field === 'priority') actual = item.priority;
        else if (field === 'epic') actual = item.epic;
        else if (field === 'sprint') actual = item.sprint;
        else if (field === 'assignee') actual = item.assignee;
        else if (field === 'component') actual = item.component;
        const eq = String(actual || '').toLowerCase() === val;
        return op === '=' ? eq : !eq;
      });
    });
  }

  if (orderPart) {
    const prioRank = { Highest: 4, High: 3, Medium: 2, Low: 1 };
    const desc = /DESC/i.test(orderPart);
    if (/priority/i.test(orderPart)) {
      filtered.sort((a, b) => desc ? (prioRank[b.priority] - prioRank[a.priority]) : (prioRank[a.priority] - prioRank[b.priority]));
    }
  }

  document.getElementById('jqlMeta').textContent = `Showing ${filtered.length} of ${DATA.issues.length} issues matching query.`;
  document.getElementById('jqlRows').innerHTML = filtered.map(i => `<tr class="issue-tr" data-key="${esc(i.key)}">
    <td><strong>${esc(i.key)}</strong></td>
    <td>${typeBadge(i.type)} ${esc(i.type)}</td>
    <td>${esc(i.summary)}</td>
    <td>${esc(i.epic || '-')}</td>
    <td>${esc(i.sprint)}</td>
    <td><span class="status-pill ${statusClass(i.status)}">${esc(i.status)}</span></td>
    <td><span class="prio prio-${esc(i.priority)}">${esc(i.priority)}</span></td>
    <td>${esc(i.assignee)}</td>
    <td>${i.story_points || '-'}</td>
  </tr>`).join('');
  document.querySelectorAll('.issue-tr').forEach(tr => tr.addEventListener('click', () => openIssue(tr.dataset.key)));
}

function renderReports() {
  const total = DATA.issues.length;
  const done = DATA.issues.filter(i => i.status === 'Done').length;
  const openBugs = DATA.issues.filter(i => i.type === 'Bug' && i.status !== 'Done').length;
  const sprint2Sp = DATA.issues.filter(i => i.sprint === 'Sprint 2').reduce((a, b) => a + (b.story_points || 0), 0);
  const sprint2Done = DATA.issues.filter(i => i.sprint === 'Sprint 2' && i.status === 'Done').reduce((a, b) => a + (b.story_points || 0), 0);
  document.getElementById('reportKpis').innerHTML = `
    <div class="kpi"><div class="lbl">Total Tracked Issues</div><div class="val">${total}</div></div>
    <div class="kpi"><div class="lbl">Completed Issues</div><div class="val" style="color:#00875a">${done} (${Math.round(done/total*100)}%)</div></div>
    <div class="kpi"><div class="lbl">Sprint 2 Story Points</div><div class="val" style="color:#0052cc">${sprint2Done} / ${sprint2Sp}</div></div>
    <div class="kpi"><div class="lbl">Open Defects (Bugs)</div><div class="val" style="color:#de350b">${openBugs}</div></div>
  `;
}

function openIssue(key) {
  const item = DATA.issues.find(i => i.key === key);
  if (!item) return;
  selectedIssueKey = key;
  document.getElementById('mKey').innerHTML = `${typeBadge(item.type)} &nbsp;${esc(item.key)} &bull; ${esc(item.type)}`;
  document.getElementById('mSummary').textContent = item.summary;
  document.getElementById('mDesc').textContent = item.description;
  document.getElementById('mAc').innerHTML = (item.acceptance_criteria || []).map(a => `<li>${esc(a)}</li>`).join('') || '<li>No acceptance criteria attached.</li>';

  const stSel = document.getElementById('mStatus');
  stSel.innerHTML = DATA.workflow.map(w => `<option value="${esc(w.id)}" ${w.id === item.status ? 'selected' : ''}>${esc(w.id)}</option>`).join('');
  document.getElementById('mType').textContent = item.type;
  document.getElementById('mPriority').textContent = item.priority;
  document.getElementById('mSp').textContent = item.story_points || '-';
  document.getElementById('mEpic').textContent = item.epic ? `${item.epic}` : '-';
  document.getElementById('mSprint').textContent = item.sprint;
  document.getElementById('mAssignee').textContent = item.assignee;
  document.getElementById('mReporter').textContent = item.reporter;
  document.getElementById('mComponent').textContent = item.component;
  document.getElementById('mEnv').textContent = item.environment || '-';
  document.getElementById('mRes').textContent = item.resolution || 'Unresolved';

  renderComments(item);
  document.getElementById('issueModal').classList.add('open');
}

function renderComments(item) {
  const box = document.getElementById('mComments');
  if (!item.comments || !item.comments.length) {
    box.innerHTML = '<div style="font-size:12px;color:#5e6c84;">No comments yet.</div>';
    return;
  }
  box.innerHTML = item.comments.map(c =>
    `<div class="comment"><div class="comment-meta"><strong>${esc(c.author)}</strong> &bull; ${esc(c.time)}</div><div>${esc(c.text)}</div></div>`
  ).join('');
}

document.querySelectorAll('[data-view]').forEach(btn => btn.addEventListener('click', () => switchView(btn.dataset.view)));
document.getElementById('boardSearch').addEventListener('input', renderBoard);
document.getElementById('epicFilter').addEventListener('change', renderBoard);
document.getElementById('clearBoardFilters').addEventListener('click', () => {
  document.getElementById('boardSearch').value = '';
  document.getElementById('epicFilter').value = '';
  activeAssignee = '';
  document.querySelectorAll('#avatarFilters .avatar').forEach(a => a.classList.remove('sel'));
  renderBoard();
});
document.getElementById('btnRunJql').addEventListener('click', runJql);
document.getElementById('mClose').addEventListener('click', () => document.getElementById('issueModal').classList.remove('open'));
document.getElementById('issueModal').addEventListener('click', e => { if (e.target.id === 'issueModal') e.target.classList.remove('open'); });
document.getElementById('mStatus').addEventListener('change', e => {
  const item = DATA.issues.find(i => i.key === selectedIssueKey);
  if (item) {
    item.status = e.target.value;
    if (item.status === 'Done' && !item.resolution) item.resolution = 'Done';
    document.getElementById('mRes').textContent = item.resolution || 'Unresolved';
    renderBoard();
  }
});
document.getElementById('btnAddComment').addEventListener('click', () => {
  const input = document.getElementById('newComment');
  const txt = input.value.trim();
  if (!txt) return;
  const item = DATA.issues.find(i => i.key === selectedIssueKey);
  if (item) {
    item.comments = item.comments || [];
    item.comments.push({ author: 'QA Reviewer', time: new Date().toISOString().slice(0, 16).replace('T', ' '), text: txt });
    input.value = '';
    renderComments(item);
  }
});
document.getElementById('btnReset').addEventListener('click', () => {
  DATA = JSON.parse(JSON.stringify(INITIAL_DATA));
  renderBoard();
  renderBacklog();
  runJql();
  renderReports();
});

initSidebarAndFilters();
renderBoard();
</script>
</body>
</html>
"""


def main():
    raw_json = DATA_FILE.read_text(encoding="utf-8")
    OUT_HTML.parent.mkdir(parents=True, exist_ok=True)
    OUT_HTML.write_text(TEMPLATE.replace("__DATA_JSON__", raw_json), encoding="utf-8")
    print(f"Generated interactive Jira simulator: {OUT_HTML}")


if __name__ == "__main__":
    main()
