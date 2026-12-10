import {
  ITEMS, CATEGORIES, GENRES, YEARS, LETTERS, SORTS,
  FEATURED, QUARK, TASKS
} from './data.js?v=1.0.6';

/* ── Icons ────────────────────────────────────────────────── */

const PATHS = {
  home: '<path d="M3 10.7 12 3l9 7.7V21a1 1 0 0 1-1 1h-5.2v-7H9.2v7H4a1 1 0 0 1-1-1z"/>',
  compass: '<circle cx="12" cy="12" r="9"/><path d="m15.5 8.5-2.1 4.9-4.9 2.1 2.1-4.9z"/>',
  search: '<circle cx="11" cy="11" r="7"/><path d="m20 20-3.2-3.2"/>',
  download: '<path d="M12 3v11"/><path d="m8 10 4 4 4-4"/><path d="M5 21h14"/>',
  settings: '<path d="M4 7h10"/><path d="M18 7h2"/><circle cx="16" cy="7" r="2"/><path d="M4 17h6"/><path d="M14 17h6"/><circle cx="12" cy="17" r="2"/>',
  play: '<path d="M8 5.5v13l10-6.5z" fill="currentColor" stroke="none"/>',
  chevronRight: '<path d="m9 5 7 7-7 7"/>',
  chevronLeft: '<path d="m15 5-7 7 7 7"/>',
  close: '<path d="m6 6 12 12M18 6 6 18"/>',
  check: '<path d="m5 12.5 4.5 4.5L19 7"/>',
  alert: '<path d="M12 4 3 20h18z"/><path d="M12 10v4"/><path d="M12 17h.01"/>',
  copy: '<rect x="9" y="9" width="11" height="11" rx="2"/><path d="M5 15V5a2 2 0 0 1 2-2h10"/>',
  quark: '<path d="M7 18a4 4 0 0 1-.6-7.95A5.5 5.5 0 0 1 17.2 9.5 3.5 3.5 0 0 1 17 18z"/><path d="M12 11v7"/><path d="m9.5 15.5 2.5 2.5 2.5-2.5"/>',
  film: '<rect x="3" y="5" width="18" height="14" rx="2"/><path d="M7 5v14M17 5v14M3 9h4M3 15h4M17 9h4M17 15h4"/>',
  tv: '<rect x="3" y="6" width="18" height="12" rx="2"/><path d="m8 3 4 3 4-3"/>',
  sparkle: '<path d="m12 3 1.8 5.2L19 10l-5.2 1.8L12 17l-1.8-5.2L5 10l5.2-1.8z"/>',
  bolt: '<path d="M13 2 4 14h6l-1 8 9-12h-6z"/>',
  star: '<path d="m12 3 2.7 5.6 6.1.9-4.4 4.3 1 6.1L12 17l-5.4 2.9 1-6.1L3.2 9.5l6.1-.9z"/>',
  mic: '<rect x="9" y="3" width="6" height="11" rx="3"/><path d="M5 11a7 7 0 0 0 14 0"/><path d="M12 18v3"/>',
  globe: '<circle cx="12" cy="12" r="9"/><path d="M3 12h18"/><path d="M12 3a15 15 0 0 1 0 18a15 15 0 0 1 0-18"/>',
  music: '<path d="M9 18V6l10-2v12"/><circle cx="6" cy="18" r="3"/><circle cx="16" cy="16" r="3"/>',
  moon: '<path d="M20 14.5A8.5 8.5 0 0 1 9.5 4 8.5 8.5 0 1 0 20 14.5z"/>',
  sun: '<circle cx="12" cy="12" r="4"/><path d="M12 2v2M12 20v2M2 12h2M20 12h2M5 5l1.5 1.5M17.5 17.5 19 19M19 5l-1.5 1.5M6.5 17.5 5 19"/>',
  external: '<path d="M14 4h6v6"/><path d="M20 4 11 13"/><path d="M20 14v5a1 1 0 0 1-1 1H5a1 1 0 0 1-1-1V5a1 1 0 0 1 1-1h5"/>',
  refresh: '<path d="M20 11a8 8 0 1 0-2.3 6.7"/><path d="M20 5v6h-6"/>',
  trash: '<path d="M4 7h16"/><path d="M9 7V5a1 1 0 0 1 1-1h4a1 1 0 0 1 1 1v2"/><path d="m6 7 1 13a1 1 0 0 0 1 1h8a1 1 0 0 0 1-1l1-13"/><path d="M10 11v6M14 11v6"/>',
  folder: '<path d="M3 7a2 2 0 0 1 2-2h4l2 2h8a2 2 0 0 1 2 2v9a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2z"/>',
};

function icon(name, cls = '') {
  return `<svg class="${cls}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">${PATHS[name] || ''}</svg>`;
}

/* ── Helpers ──────────────────────────────────────────────── */

const $ = (sel, root = document) => root.querySelector(sel);
const $$ = (sel, root = document) => [...root.querySelectorAll(sel)];
const esc = (s) => String(s ?? '').replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
const reducedMotion = () => state.reduced || matchMedia('(prefers-reduced-motion: reduce)').matches;

function hashNum(s) {
  let h = 2166136261;
  for (const c of String(s)) { h ^= c.charCodeAt(0); h = Math.imul(h, 16777619); }
  return h >>> 0;
}
function hashHex(s) { return hashNum(s).toString(16).padStart(8, '0'); }
function letterOf(item) { return String.fromCharCode(65 + (hashNum(item.id) % 26)); }

function copyText(text) {
  const done = () => toast('已复制链接');
  if (navigator.clipboard && window.isSecureContext) {
    navigator.clipboard.writeText(text).then(done).catch(() => fallbackCopy(text, done));
  } else fallbackCopy(text, done);
}
function fallbackCopy(text, done) {
  const ta = document.createElement('textarea');
  ta.value = text;
  ta.style.cssText = 'position:fixed;opacity:0';
  document.body.appendChild(ta);
  ta.select();
  try { document.execCommand('copy'); done(); } catch { toast('复制失败，请手动选择'); }
  ta.remove();
}

/* ── State ────────────────────────────────────────────────── */

const state = {
  view: 'home',
  cat: 'short',
  page: 1,
  filters: { genre: '全部', year: '全部', letter: '全部', sort: '时间' },
  tasks: [],
  saved: new Set(),
  savePath: QUARK.savePath,
  quark: { logged_in: false, nickname: '', savePath: QUARK.savePath, cookie_set: false },
  csrf: '',
  taskSig: '',
  cacheBytes: 0,
  home: null,
  itemIndex: new Map(),
  theme: 'dark',
  reduced: false,
  searchIndex: 0,
  searchResults: [],
  taskFilter: '全部',
  lastFocus: null,
  browse: { key: '', loading: false, items: [], pages: 1, page: 1, filters: null, seq: 0 },
};

const view = $('#view');

const CAT_ICON = {
  movie: 'film', series: 'tv', premium: 'sparkle', short: 'bolt',
  anime: 'star', variety: 'mic', doc: 'globe', music: 'music',
};

let LIVE = false;

function normalizeItem(it) {
  return {
    ...it,
    year: it.year || '',
    cat: it.cat || '',
    area: it.area || '',
    remarks: it.remarks || '',
    actors: Array.isArray(it.actors) ? it.actors : [],
    genres: Array.isArray(it.genres) ? it.genres : [],
    rating: it.rating || null,
    demo: !!it.demo,
  };
}

function indexItems(items) {
  (items || []).forEach((item) => {
    if (item && item.id) state.itemIndex.set(String(item.id), item);
  });
}

async function loadHome() {
  try {
    const r = await fetch('/api/home', { cache: 'no-store' });
    if (!r.ok) return false;
    const d = await r.json();
    if (!d.ok || !Array.isArray(d.sections)) return false;
    if (Array.isArray(d.categories) && d.categories.length) {
      CATEGORIES.splice(0, CATEGORIES.length, ...d.categories.map((c) => ({
        ...c, icon: CAT_ICON[c.id] || 'film',
      })));
    }
    state.home = {
      banners: d.banners || [],
      sections: d.sections || [],
      featured: d.featured ? normalizeItem(d.featured) : null,
    };
    if (state.home.featured) {
      for (const k of Object.keys(FEATURED)) delete FEATURED[k];
      Object.assign(FEATURED, state.home.featured);
    }
    if (d.savePath) { state.savePath = d.savePath; QUARK.savePath = d.savePath; }
    if (d.quark) state.quark = { ...state.quark, ...d.quark };
    state.itemIndex.clear();
    state.home.sections.forEach((s) => indexItems(s.items));
    indexItems(state.home.banners);
    if (state.home.featured) indexItems([state.home.featured]);
    LIVE = true;
    return true;
  } catch {
    return false;
  }
}

function localHome() {
  state.itemIndex.clear();
  ITEMS.forEach((item) => state.itemIndex.set(String(item.id), item));
  state.home = {
    banners: [],
    sections: CATEGORIES.map((c) => ({
      title: c.name,
      items: ITEMS.filter((i) => i.catId === c.id),
    })),
    featured: FEATURED,
  };
}

/* ── 后端 API / 任务 ─────────────────────────────────────── */

function readCookie(name) {
  const m = document.cookie.match(new RegExp('(?:^|;\\s*)' + name + '=([^;]+)'));
  return m ? decodeURIComponent(m[1]) : '';
}

async function apiGet(path) {
  try {
    const r = await fetch(path, { cache: 'no-store' });
    const d = await r.json().catch(() => ({}));
    return { ok: r.ok && d.ok, status: r.status, ...d };
  } catch {
    return { ok: false, status: 0, error: '网络错误' };
  }
}

async function apiPost(path, body) {
  const token = state.csrf || readCookie('ouying_csrf');
  const headers = { 'Content-Type': 'application/json' };
  if (token) headers['X-CSRF-Token'] = token;
  try {
    const r = await fetch(path, { method: 'POST', headers, body: JSON.stringify(body || {}) });
    const d = await r.json().catch(() => ({}));
    return { ok: r.ok && d.ok, status: r.status, ...d };
  } catch {
    return { ok: false, status: 0, error: '网络错误' };
  }
}

function timeAgo(ts) {
  const t = Number(ts) || 0;
  if (!t) return '';
  const diff = Math.max(0, Date.now() / 1000 - t);
  if (diff < 60) return '刚刚';
  if (diff < 3600) return `${Math.floor(diff / 60)} 分钟前`;
  if (diff < 86400) return `${Math.floor(diff / 3600)} 小时前`;
  if (diff < 86400 * 7) return `${Math.floor(diff / 86400)} 天前`;
  const d = new Date(t * 1000);
  return `${d.getMonth() + 1} 月 ${d.getDate()} 日`;
}

function formatBytes(n) {
  n = Number(n) || 0;
  if (n <= 0) return '0 B';
  const units = ['B', 'KB', 'MB', 'GB'];
  let i = 0;
  while (n >= 1024 && i < units.length - 1) { n /= 1024; i += 1; }
  return `${n.toFixed(i ? 1 : 0)} ${units[i]}`;
}

function statusLabel(status) {
  return {
    queued: '排队中', running: '转存中', success: '已完成',
    failed: '失败', canceled: '已取消',
  }[status] || status;
}

function updateQuarkUI() {
  const dot = $('#quark-dot');
  const text = $('#quark-text');
  const lat = $('#quark-latency');
  if (!dot || !text) return;
  if (state.quark.logged_in) {
    dot.className = 'dot ok';
    text.textContent = state.quark.nickname ? `夸克 · ${state.quark.nickname}` : '夸克已连接';
    if (lat) lat.textContent = '已登录';
  } else {
    dot.className = 'dot off';
    text.textContent = '夸克未登录';
    if (lat) lat.textContent = '点此登录';
  }
}

async function refreshTasks() {
  if (!LIVE) return;
  const r = await apiGet('/api/tasks?limit=50');
  if (!r.ok) return;
  state.tasks = r.tasks || [];
  const sig = state.tasks.map((t) => [t.id, t.status, t.progress]).join('|');
  updateTaskBadge();
  updateQuarkUI();
  if (sig !== state.taskSig) {
    state.taskSig = sig;
    if (state.view === 'tasks') renderTasks();
    if (state.view === 'home' && window.scrollY < 200) renderHome();
  }
}

/* ── 夸克登录 / 任务操作 ─────────────────────────────────── */

let qrTimer = null;
let qrToken = '';

function openQuarkLogin() {
  if ($('.login-overlay')) return;
  const overlay = document.createElement('div');
  overlay.className = 'login-overlay';
  overlay.innerHTML = `<div class="login-modal" role="dialog" aria-modal="true" aria-label="登录夸克">
    <div class="login-head">
      <h2>登录夸克</h2>
      <button class="icon-btn pressable" type="button" data-close-login aria-label="关闭">${icon('close')}</button>
    </div>
    <div class="login-tabs">
      <button class="login-tab active pressable" type="button" data-login-tab="qr">扫码登录</button>
      <button class="login-tab pressable" type="button" data-login-tab="cookie">Cookie 登录</button>
    </div>
    <div class="login-pane" data-login-pane="qr">
      <div class="qr-wrap">
        <div id="qr-code" class="qr-code"></div>
        <div id="qr-status" class="qr-status">正在获取二维码…</div>
      </div>
      <p class="qr-hint">用夸克 App 扫描二维码，手机确认后自动登录。二维码失效可点刷新。</p>
      <div class="login-actions">
        <button class="btn ghost pressable" type="button" data-close-login>取消</button>
        <button class="btn primary pressable" type="button" id="qr-refresh">刷新二维码</button>
      </div>
    </div>
    <div class="login-pane" data-login-pane="cookie" hidden>
      <ol class="login-steps">
        <li>打开 <a href="https://pan.quark.cn/" target="_blank" rel="noopener">pan.quark.cn</a> 并登录。</li>
        <li>按 F12 → Network（网络）→ 刷新 → 点任意请求 → 复制 Request Headers 里的 Cookie。</li>
        <li>必须是完整 Cookie，至少包含 <code>__uid</code>、<code>__pus</code>、<code>__puus</code>；只剩 <code>__puus</code> 会报 cipherText 错误。</li>
      </ol>
      <textarea id="quark-cookie" class="cookie-input" placeholder="__uid=...; __pus=...; __puus=..." spellcheck="false" aria-label="夸克 Cookie"></textarea>
      <div class="login-error" id="login-error"></div>
      <div class="login-actions">
        <button class="btn ghost pressable" type="button" data-close-login>取消</button>
        <button class="btn primary pressable" type="button" id="save-quark">保存并验证</button>
      </div>
    </div>
  </div>`;
  $('#overlay-root').appendChild(overlay);
  overlay.addEventListener('click', (e) => { if (e.target === overlay) closeQuarkLogin(); });
  overlay.querySelectorAll('[data-close-login]').forEach((b) => b.addEventListener('click', closeQuarkLogin));
  overlay.querySelectorAll('[data-login-tab]').forEach((btn) => {
    btn.addEventListener('click', () => {
      const tab = btn.dataset.loginTab;
      overlay.querySelectorAll('[data-login-tab]').forEach((b) => b.classList.toggle('active', b === btn));
      overlay.querySelectorAll('[data-login-pane]').forEach((pane) => {
        pane.hidden = pane.dataset.loginPane !== tab;
      });
      if (tab === 'qr') {
        if (!qrToken) startQrLogin();
      } else {
        stopQrPolling();
      }
    });
  });
  $('#save-quark').addEventListener('click', saveQuarkCookie);
  $('#qr-refresh').addEventListener('click', startQrLogin);
  syncBodyLock();
  startQrLogin();
}

function stopQrPolling() {
  if (qrTimer) { clearInterval(qrTimer); qrTimer = null; }
  qrToken = '';
}

async function startQrLogin() {
  stopQrPolling();
  const box = $('#qr-code');
  const status = $('#qr-status');
  if (!box || !status) return;
  box.innerHTML = '';
  status.textContent = '正在获取二维码…';
  const r = await apiPost('/api/quark/qr/start', {});
  if (!r.ok) { status.textContent = r.error || '获取二维码失败'; return; }
  qrToken = r.token;
  try {
    box.innerHTML = '';
    new QRCode(box, {
      text: r.payload, width: 180, height: 180,
      colorDark: '#111111', colorLight: '#ffffff',
      correctLevel: QRCode.CorrectLevel.M,
    });
  } catch {
    status.textContent = '二维码渲染失败';
    return;
  }
  status.textContent = '等待扫码…';
  qrTimer = setInterval(pollQrLogin, 2000);
}

async function pollQrLogin() {
  if (!qrToken) return;
  const status = $('#qr-status');
  const r = await apiPost('/api/quark/qr/poll', { token: qrToken });
  if (!r.ok) {
    if (status) status.textContent = r.error || '查询扫码状态失败';
    return;
  }
  if (r.status === 'waiting') {
    if (status) status.textContent = '等待扫码…';
  } else if (r.status === 'expired') {
    stopQrPolling();
    if (status) status.textContent = '二维码已过期，点「刷新二维码」';
  } else if (r.status === 'confirmed') {
    stopQrPolling();
    state.quark = { ...state.quark, ...(r.quark || {}) };
    updateQuarkUI();
    refreshSaveLabels();
    closeQuarkLogin();
    toast(`已连接夸克${r.quark && r.quark.nickname ? ' · ' + r.quark.nickname : ''}`);
    if (state.view === 'settings') renderSettings();
  }
}

function closeQuarkLogin() {
  stopQrPolling();
  const overlay = $('.login-overlay');
  if (overlay) { overlay.remove(); syncBodyLock(); }
}

async function saveQuarkCookie() {
  const input = $('#quark-cookie');
  const err = $('#login-error');
  const btn = $('#save-quark');
  const cookie = (input.value || '').trim();
  if (!cookie) { err.textContent = '先粘贴 Cookie'; return; }
  btn.disabled = true;
  btn.textContent = '验证中…';
  err.textContent = '';
  const r = await apiPost('/api/quark/login', { cookie });
  btn.disabled = false;
  btn.textContent = '保存并验证';
  if (!r.ok) { err.textContent = r.error || '登录失败'; return; }
  state.quark = { ...state.quark, ...(r.quark || {}) };
  updateQuarkUI();
  refreshSaveLabels();
  closeQuarkLogin();
  toast(`已连接夸克${r.quark && r.quark.nickname ? ' · ' + r.quark.nickname : ''}`);
  if (state.view === 'settings') renderSettings();
}

async function checkQuark() {
  const r = await apiPost('/api/quark/check', {});
  if (r.ok) {
    state.quark = { ...state.quark, ...(r.quark || {}) };
    updateQuarkUI();
    toast('夸克连接正常');
    if (state.view === 'settings') renderSettings();
  } else {
    toast(r.error || '检测失败');
  }
}

async function logoutQuark() {
  const r = await apiPost('/api/quark/logout', {});
  if (r.ok) {
    state.quark = { ...state.quark, ...(r.quark || {}) };
    updateQuarkUI();
    refreshSaveLabels();
    toast('已退出夸克');
    if (state.view === 'settings') renderSettings();
  } else {
    toast(r.error || '退出失败');
  }
}

function refreshSaveLabels() {
  $$('[data-save]').forEach((b) => {
    const s = $('span', b);
    if (!s) return;
    const st = saveState(b.dataset.share || '');
    s.textContent = st.text;
    b.disabled = st.disabled;
  });
}

async function deleteTaskRecord(id) {
  if (!LIVE) {
    state.tasks = state.tasks.filter((t) => t.id !== id);
    updateTaskBadge();
    renderTasks();
    toast('记录已删除');
    return;
  }
  const r = await apiPost('/api/tasks/' + id + '/delete', {});
  if (r.ok) { toast('记录已删除'); await refreshTasks(); }
  else toast(r.error || '删除失败');
}

async function clearTaskRecords() {
  if (!LIVE) {
    state.tasks = state.tasks.filter((t) => !['success', 'failed', 'canceled'].includes(t.status));
    updateTaskBadge();
    renderTasks();
    toast('记录已删除');
    return;
  }
  const r = await apiPost('/api/tasks/clear', {});
  if (r.ok) { toast(`已删除 ${r.deleted || 0} 条记录`); await refreshTasks(); }
  else toast(r.error || '删除失败');
}

async function retryTaskLive(id) {
  const r = await apiPost('/api/tasks/' + id + '/retry', {});
  if (r.ok) { toast('已重新排队'); await refreshTasks(); }
  else toast(r.error || '重试失败');
}

async function cancelTaskLive(id) {
  const r = await apiPost('/api/tasks/' + id + '/cancel', {});
  if (r.ok) { toast('已取消'); await refreshTasks(); }
  else toast(r.error || '取消失败');
}

function renderLoading() {
  view.innerHTML = `<div class="loading-simple" aria-busy="true">正在加载…</div>`;
}


/* ── Poster / card ────────────────────────────────────────── */

function posterHTML(item, { rating = true } = {}) {
  const initial = esc(item.title.slice(0, 1));
  return `<div class="poster" data-initial="${initial}">
    <img src="${esc(item.poster)}" alt="${esc(item.title)}" loading="lazy" decoding="async"
         onerror="this.closest('.poster').classList.add('img-fail')">
    ${item.remarks ? `<span class="badge">${esc(item.remarks)}</span>` : ''}
    ${rating && item.rating ? `<span class="rating-badge">${icon('star')}${item.rating}</span>` : ''}
    <span class="play-dot"><span>${icon('play')}</span></span>
  </div>`;
}

function cardHTML(item) {
  const meta = [item.year, item.cat].filter(Boolean)
    .map((x, i) => `${i ? '<span class="sep"></span>' : ''}<span>${esc(x)}</span>`).join('');
  return `<a class="card pressable" href="#" data-open="${esc(item.id)}" aria-label="${esc(item.title)}">
    ${posterHTML(item)}
    <div class="card-title">${esc(item.title)}</div>
    <div class="card-meta">${meta}</div>
  </a>`;
}

function railHTML(cat, items) {
  const more = cat.id
    ? `<a class="more" href="#" data-browse="${cat.id}">查看全部 ${icon('chevronRight')}</a>`
    : '';
  return `<section class="section">
    <div class="section-head">
      <h2>${esc(cat.name)}</h2>
      ${more}
    </div>
    <div class="rail-wrap">
      <button class="rail-nav prev" type="button" data-scroll="-1" aria-label="向左滚动">${icon('chevronLeft')}</button>
      <div class="rail-track">${items.map(cardHTML).join('')}</div>
      <button class="rail-nav next" type="button" data-scroll="1" aria-label="向右滚动">${icon('chevronRight')}</button>
    </div>
  </section>`;
}

function sectionHTML(section) {
  const cat = CATEGORIES.find((c) => c.name === section.title);
  return railHTML({ id: cat ? cat.id : '', name: section.title }, (section.items || []).slice(0, 8));
}

/* ── Home ─────────────────────────────────────────────────── */

function taskMiniHTML(t) {
  const label = statusLabel(t.status);
  const dotCls = t.status === 'success' ? 'ok'
    : (t.status === 'running' || t.status === 'queued') ? 'slow'
      : t.status === 'failed' ? 'off' : '';
  const when = timeAgo(t.created) || t.time || '';
  return `<div class="task-mini pressable" data-nav="tasks" role="button" tabindex="0">
    <img src="${esc(t.poster)}" alt="">
    <div class="task-mini-body">
      <div class="task-mini-title">${esc(t.title)}</div>
      <div class="task-mini-sub"><span class="dot ${dotCls}"></span><span>${label}</span><span>·</span><span>${esc(when)}</span></div>
      <div class="task-bar"><i style="width:${t.progress || 0}%"></i></div>
    </div>
  </div>`;
}

function taskStripHTML() {
  if (!state.tasks.length) return '';
  return `<section class="section">
    <div class="section-head">
      <h2>最近转存</h2>
      <a class="more" href="#" data-nav="tasks">全部任务 ${icon('chevronRight')}</a>
    </div>
    <div class="task-strip">${state.tasks.slice(0, 3).map(taskMiniHTML).join('')}</div>
  </section>`;
}

function renderHome() {
  const f = (state.home && state.home.featured) || FEATURED;
  const art = f.backdrop || f.poster || '';
  const sections = (state.home && state.home.sections) || [];
  view.innerHTML = `
    <section class="hero">
      <div class="hero-bg" style="background-image:url('${esc(art)}')"></div>
      <div class="hero-scrim"></div>
      <div class="hero-body">
        <div class="eyebrow">本周精选</div>
        <h1>${esc(f.title)}</h1>
        <div class="hero-meta">
          ${f.rating ? `<span class="chip-glass amber">${icon('star')} ${f.rating}</span>` : ''}
          ${f.year ? `<span class="chip-glass">${esc(f.year)}</span>` : ''}
          ${f.cat ? `<span class="chip-glass">${esc(f.cat)}</span>` : ''}
          ${f.remarks ? `<span class="chip-glass">${esc(f.remarks)}</span>` : ''}
        </div>
        ${f.desc ? `<p>${esc(f.desc)}</p>` : ''}
        <div class="hero-actions">
          <button class="btn primary pressable" type="button" data-open="${esc(f.id)}">${icon('play')}查看详情</button>
        </div>
      </div>
      <div class="hero-poster"><img src="${esc(f.poster || art)}" alt="${esc(f.title)}"></div>
    </section>
    ${taskStripHTML()}
    ${sections.map(sectionHTML).join('')}
  `;
}

/* ── Browse ───────────────────────────────────────────────── */

function filteredItems() {
  let arr = ITEMS.filter((i) => i.catId === state.cat);
  const f = state.filters;
  if (f.genre !== '全部') arr = arr.filter((i) => i.genres.includes(f.genre));
  if (f.year !== '全部') arr = arr.filter((i) => i.year === f.year);
  if (f.letter !== '全部') arr = arr.filter((i) => letterOf(i) === f.letter);
  if (f.sort === '评分') arr = [...arr].sort((a, b) => b.rating - a.rating);
  if (f.sort === '人气') arr = [...arr].sort((a, b) => b.episodes - a.episodes);
  return arr;
}

function filterRow(label, values, key) {
  return `<div class="filter-row">
    <span class="filter-label">${label}</span>
    <div class="chips">${values.map((v) => `<button class="chip pressable ${state.filters[key] === v ? 'active' : ''}" type="button" data-filter="${key}" data-value="${esc(v)}">${esc(v)}</button>`).join('')}</div>
  </div>`;
}

function emptyHTML(retry = false) {
  return `<div class="empty">
    <h3>${retry ? '源站暂时不可用' : '没有匹配的影片'}</h3>
    <p>${retry ? '镜像可能被拦截，或网络不通。' : '换个筛选条件，或清除全部筛选。'}</p>
    <button class="btn primary pressable" type="button" data-action="${retry ? 'retry-browse' : 'clear-filters'}">${retry ? '重试' : '清除筛选'}</button>
  </div>`;
}

function pagerHTML(pages) {
  const cur = state.page;
  const nums = [];
  const start = Math.max(1, Math.min(cur - 2, pages - 4));
  const end = Math.min(pages, start + 4);
  for (let p = start; p <= end; p++) nums.push(p);
  return `<div class="pager">
    <button class="pressable" type="button" data-page="${cur - 1}" ${cur === 1 ? 'disabled' : ''} aria-label="上一页">${icon('chevronLeft')}</button>
    ${nums.map((p) => `<button class="pressable ${p === cur ? 'active' : ''}" type="button" data-page="${p}">${p}</button>`).join('')}
    ${end < pages ? '<span class="pager-info">…</span>' : ''}
    <button class="pressable" type="button" data-page="${cur + 1}" ${cur === pages ? 'disabled' : ''} aria-label="下一页">${icon('chevronRight')}</button>
  </div>`;
}

function browseFilterValues(cat, data) {
  const f = data.filters || {};
  const values = (key, fallback) => {
    const arr = f[key];
    if (Array.isArray(arr) && arr.length) {
      return arr.map((x) => (typeof x === 'string' ? x : x.label)).filter(Boolean);
    }
    return fallback;
  };
  return {
    genre: values('genre', GENRES[cat.id] || GENRES.movie),
    year: values('year', YEARS),
    letter: values('letter', LETTERS),
    sort: values('sort', SORTS),
  };
}

function paintBrowse(cat, data) {
  const items = data.items || [];
  indexItems(items);
  const pages = data.pages || 1;
  const page = data.page || 1;
  state.page = page;
  const fv = browseFilterValues(cat, data);
  const subtitle = pages > 1
    ? `第 ${page} / ${pages} 页 · 本页 ${items.length} 部`
    : `${items.length} 部影片`;
  const grid = data.loading
    ? `<div class="poster-grid">${'<div class="skeleton skeleton-card"></div>'.repeat(12)}</div>`
    : (items.length
      ? `<div class="poster-grid">${items.map(cardHTML).join('')}</div>`
      : emptyHTML(!!data.error));
  view.innerHTML = `
    <div class="page-head">
      <div>
        <h1>片库</h1>
        <p>${esc(cat.name)} · ${subtitle} · 数据来自 wogg.net</p>
      </div>
      <button class="btn ghost small pressable" type="button" data-action="search">${icon('search')}搜索</button>
    </div>
    <div class="tabs">${CATEGORIES.map((c) => `<button class="tab pressable ${c.id === state.cat ? 'active' : ''}" type="button" data-cat="${c.id}">${c.name}</button>`).join('')}</div>
    <div class="filters">
      ${filterRow('剧情', fv.genre, 'genre')}
      ${filterRow('年份', fv.year, 'year')}
      ${filterRow('字母', fv.letter, 'letter')}
      ${filterRow('排序', fv.sort, 'sort')}
    </div>
    ${grid}
    ${!data.loading && pages > 1 ? pagerHTML(pages) : ''}
  `;
}

function renderBrowseLocal(cat) {
  const arr = filteredItems();
  const pageSize = 18;
  const pages = Math.max(1, Math.ceil(arr.length / pageSize));
  if (state.page > pages) state.page = 1;
  const pageItems = arr.slice((state.page - 1) * pageSize, state.page * pageSize);
  const toOptions = (values) => values.map((label) => ({ label }));
  paintBrowse(cat, {
    items: pageItems,
    pages,
    page: state.page,
    loading: false,
    filters: {
      genre: toOptions(GENRES[cat.id] || GENRES.movie),
      year: toOptions(YEARS),
      letter: toOptions(LETTERS),
      sort: toOptions(SORTS),
    },
  });
}

async function renderBrowse() {
  const cat = CATEGORIES.find((c) => c.id === state.cat) || CATEGORIES[0];
  if (!LIVE) { renderBrowseLocal(cat); return; }

  const key = [cat.id, state.page, state.filters.genre, state.filters.year,
    state.filters.letter, state.filters.sort].join('|');
  if (state.browse.key === key) { paintBrowse(cat, state.browse); return; }

  const seq = (state.browse.seq || 0) + 1;
  state.browse = {
    key, loading: true, items: [], pages: 1, page: state.page,
    filters: state.browse.filters, seq,
  };
  paintBrowse(cat, state.browse);

  const params = new URLSearchParams({ cat: cat.id, page: String(state.page) });
  for (const k of ['genre', 'year', 'letter', 'sort']) {
    if (state.filters[k] && state.filters[k] !== '全部' && !(k === 'sort' && state.filters[k] === '时间')) {
      params.set(k, state.filters[k]);
    }
  }
  try {
    const r = await fetch('/api/browse?' + params.toString(), { cache: 'no-store' });
    const d = await r.json();
    if (seq !== state.browse.seq || state.view !== 'browse') return;
    if (!d.ok) throw new Error(d.error || 'source');
    state.browse = {
      key, loading: false, items: (d.items || []).map(normalizeItem),
      pages: d.pages || 1, page: d.page || state.page, filters: d.filters || null, seq,
    };
  } catch {
    if (seq !== state.browse.seq || state.view !== 'browse') return;
    state.browse = {
      key, loading: false, items: [], pages: 1, page: 1,
      filters: null, error: true, seq,
    };
  }
  paintBrowse(cat, state.browse);
}

/* ── Tasks ────────────────────────────────────────────────── */

function taskRowHTML(t) {
  const label = statusLabel(t.status);
  const when = timeAgo(t.created) || t.time || '';
  const msg = t.message || '';
  const deletable = ['success', 'failed', 'canceled'].includes(t.status);
  const actions = [
    t.status === 'failed' ? `<button class="btn ghost small pressable" type="button" data-retry="${esc(t.id)}">${icon('refresh')}重试</button>` : '',
    t.status === 'queued' ? `<button class="btn ghost small pressable" type="button" data-cancel="${esc(t.id)}">取消</button>` : '',
    t.status === 'success' ? `<button class="btn ghost small pressable" type="button" data-action="open-quark">${icon('external')}打开</button>` : '',
    t.status === 'running' ? `<span style="color:var(--text-3);font-size:12px">${t.progress || 0}%</span>` : '',
    deletable ? `<button class="btn ghost small danger-ghost pressable" type="button" data-delete="${esc(t.id)}">${icon('trash')}删除</button>` : '',
  ].join('');
  return `<div class="task-row ${t.status}" data-task="${esc(t.id)}" data-status="${t.status}">
    <img src="${esc(t.poster)}" alt="" onerror="this.style.visibility='hidden'">
    <div>
      <div class="task-title">${esc(t.title || '未命名资源')}</div>
      <div class="task-sub">
        <span class="task-status status-${t.status}">${label}</span>
        <span>${esc(t.save_path || '')}</span><span>·</span><span>${esc(when)}</span>
      </div>
      ${msg ? `<div class="task-message">${esc(msg)}</div>` : ''}
      <div class="task-bar"><i style="width:${t.progress || 0}%"></i></div>
    </div>
    <div class="task-actions">${actions}</div>
  </div>`;
}

function renderTasks() {
  const map = { 全部: null, 排队中: 'queued', 转存中: 'running', 已完成: 'success', 失败: 'failed' };
  const arr = state.tasks.filter((t) => !map[state.taskFilter] || t.status === map[state.taskFilter]);
  const loginHint = state.quark.logged_in ? '' : `<div class="banner-hint">
      <span>${icon('alert')} 还没登录夸克，任务无法真正写入网盘。</span>
      <button class="btn primary small pressable" type="button" data-action="quark-login">登录夸克</button>
    </div>`;
  view.innerHTML = `
    <div class="page-head">
      <div><h1>转存任务</h1><p>夸克目录 ${esc(state.quark.savePath)} · ${state.tasks.length} 个记录${state.quark.logged_in ? '' : ' · 未登录'}</p></div>
      <div style="display:flex;gap:8px;flex-wrap:wrap">
        ${state.tasks.some((t) => ['success', 'failed', 'canceled'].includes(t.status)) ? `<button class="btn ghost small danger-ghost pressable" type="button" data-action="clear-tasks">${icon('trash')}删除记录</button>` : ''}
        <button class="btn ghost small pressable" type="button" data-action="open-quark">${icon('external')}打开夸克</button>
      </div>
    </div>
    ${loginHint}
    <div class="task-toolbar">
      <div class="segmented">${Object.keys(map).map((f) => `<button class="pressable ${state.taskFilter === f ? 'active' : ''}" type="button" data-task-filter="${f}">${f}</button>`).join('')}</div>
      <span style="color:var(--text-3);font-size:12px">自动刷新 · 2s</span>
    </div>
    <div class="task-list">${arr.length ? arr.map(taskRowHTML).join('') : `<div class="empty">
      <h3>还没有转存任务</h3>
      <p>从详情页点「转存到夸克」，任务会出现在这里。</p>
      <button class="btn primary pressable" type="button" data-nav="home">去发现</button>
    </div>`}</div>
  `;
}

/* ── Settings ─────────────────────────────────────────────── */

function renderSettings() {
  view.innerHTML = `
    <div class="page-head"><div><h1>设置</h1><p>源、夸克账号与外观</p></div></div>
    <div class="settings">
      <section class="setting-card">
        <h2>源站</h2>
        <p class="hint">内置分类地址，不需要也不能单独设置网站地址。</p>
        ${CATEGORIES.map((c) => {
          const url = c.url || (c.wogg ? `https://www.wogg.net/vodtype/${c.wogg}.html` : '');
          return url ? `<div class="mirror"><span class="dot ok"></span><span>${esc(url)}</span><button class="btn ghost small pressable" type="button" data-copy="${esc(url)}">复制</button></div>` : '';
        }).join('')}
      </section>

      <section class="setting-card">
        <h2>夸克账号</h2>
        <p class="hint">Cookie 只保存在本机，0600 权限；不会返回给前端，也不会进安装包。</p>
        <div class="setting-row">
          <div><div class="label">连接状态</div><div class="sub">${state.quark.logged_in ? `已连接 · ${esc(state.quark.nickname || '夸克账号')}` : '未登录，转存前先登录'}</div></div>
          <span class="task-status ${state.quark.logged_in ? 'status-success' : 'status-failed'}">${state.quark.logged_in ? '已登录' : '未登录'}</span>
        </div>
        <div class="setting-row">
          <div><div class="label">默认保存目录</div><div class="sub">不存在会自动创建；转存时仍可临时改</div></div>
          <input class="input" id="save-path" value="${esc(state.quark.savePath || state.savePath)}" aria-label="默认保存目录">
        </div>
        <div class="setting-row">
          <div><div class="label">${state.quark.logged_in ? '账号操作' : '登录夸克'}</div><div class="sub">${state.quark.logged_in ? 'Cookie 失效时可重新登录' : '在浏览器登录 pan.quark.cn 后复制 Cookie'}</div></div>
          <div style="display:flex;gap:8px;flex-wrap:wrap">
            ${state.quark.logged_in
              ? `<button class="btn ghost small pressable" type="button" data-action="quark-check">检测连接</button>
                 <button class="btn ghost small pressable" type="button" data-action="quark-logout">退出登录</button>
                 <button class="btn primary small pressable" type="button" data-action="quark-login">更新 Cookie</button>`
              : `<button class="btn primary small pressable" type="button" data-action="quark-login">登录夸克</button>`}
          </div>
        </div>
        <div class="setting-row">
          <div><div class="label">打开夸克网盘</div><div class="sub">查看真实转存结果</div></div>
          <a class="btn ghost small" href="https://pan.quark.cn/" target="_blank" rel="noopener">打开</a>
        </div>
      </section>

      <section class="setting-card">
        <h2>外观</h2>
        <div class="setting-row">
          <div><div class="label">主题</div><div class="sub">跟随系统或手动切换</div></div>
          <div class="segmented">
            <button class="pressable ${state.theme === 'dark' ? 'active' : ''}" type="button" data-theme-set="dark">深色</button>
            <button class="pressable ${state.theme === 'light' ? 'active' : ''}" type="button" data-theme-set="light">浅色</button>
          </div>
        </div>
        <div class="setting-row">
          <div><div class="label">减弱动效</div><div class="sub">用交叉淡入替代位移与回弹</div></div>
          <button class="switch ${state.reduced ? 'on' : ''}" type="button" data-action="reduced" aria-pressed="${state.reduced}" aria-label="减弱动效"></button>
        </div>
      </section>

      <section class="setting-card">
        <h2>缓存</h2>
        <div class="setting-row"><div><div class="label">本地缓存</div><div class="sub">首页 5 分钟 · 片库 10 分钟 · 详情 30 分钟</div></div><span id="cache-size" style="color:var(--text-3);font-size:12px">${formatBytes(state.cacheBytes)}</span></div>
        <div class="setting-row"><div><div class="label">清理缓存</div><div class="sub">不会删除转存记录</div></div><button class="btn ghost small pressable" type="button" data-action="clear-cache">清理</button></div>
      </section>

      <section class="setting-card">
        <h2>关于</h2>
        <p class="hint">偶影 1.0.6 · 原生 FPK · x86 / arm</p>
        <p class="disclaimer">本应用不含任何影视内容，也不内置任何片源与账号。资源链接来自内置的第三方站点，转存使用你自己的夸克账号。请只访问你有权访问的内容，并遵守当地法律法规与站点条款。</p>
      </section>
    </div>
  `;
  if (LIVE) {
    apiGet('/api/settings').then((r) => {
      if (!r.ok) return;
      state.cacheBytes = r.cache_bytes || 0;
      const el = $('#cache-size');
      if (el) el.textContent = formatBytes(state.cacheBytes);
    });
  }
}

/* ── Navigation ───────────────────────────────────────────── */

function updateNav() {
  $$('[data-nav]').forEach((el) => el.classList.toggle('active', el.dataset.nav === state.view));
}

function navigate(next) {
  state.view = next;
  if (next === 'browse' && !CATEGORIES.some((c) => c.id === state.cat)) state.cat = 'short';
  renderView();
  window.scrollTo({ top: 0, behavior: 'auto' });
}

function renderView() {
  if (state.view === 'home') renderHome();
  else if (state.view === 'browse') renderBrowse();
  else if (state.view === 'tasks') renderTasks();
  else if (state.view === 'settings') renderSettings();
  updateNav();
  updateTaskBadge();
}

/* ── Detail ───────────────────────────────────────────────── */

function findTaskForUrl(url) {
  if (!url) return null;
  return state.tasks.find((t) => t.share_url === url
    && ['queued', 'running', 'success'].includes(t.status)) || null;
}

function saveState(url) {
  if (!LIVE) return { text: '转存', disabled: false };
  const task = findTaskForUrl(url);
  if (task) {
    return {
      text: task.status === 'success' ? '已转存' : task.status === 'running' ? '转存中' : '已提交',
      disabled: true,
    };
  }
  if (!state.quark.logged_in) return { text: '登录后转存', disabled: false };
  return { text: '转存', disabled: false };
}

function detailActionsHTML(item, sources) {
  const quark = (sources || []).find((s) => s.type === 'quark');
  const st = quark
    ? saveState(quark.url)
    : { text: sources ? '无夸克链接' : '读取链接…', disabled: true };
  const firstUrl = sources && sources[0] ? sources[0].url : '';
  return `<button class="btn primary pressable" type="button" data-save="${esc(item.id)}" ${quark ? `data-share="${esc(quark.url)}"` : ''} ${st.disabled ? 'disabled' : ''}>${icon(st.text === '已转存' ? 'check' : 'quark')}<span>${st.text}</span></button>
    <button class="btn ghost pressable" type="button" data-copy="${esc(firstUrl)}" ${firstUrl ? '' : 'disabled'}>${icon('copy')}复制链接</button>
    <button class="btn ghost pressable" type="button" data-action="open-origin" data-url="https://www.wogg.net/voddetail/${esc(item.id)}.html">${icon('external')}原页</button>`;
}

async function submitSave(itemId, shareUrl) {
  if (!LIVE) { simulateSave(itemId); return; }
  if (!state.quark.logged_in) { openQuarkLogin(); return; }
  let url = shareUrl;
  if (!url) {
    const item = state.itemIndex.get(String(itemId)) || {};
    const quark = (item.sources || []).find((s) => s.type === 'quark');
    url = quark ? quark.url : '';
  }
  if (!url) { toast('这个条目没有夸克链接'); return; }
  const item = state.itemIndex.get(String(itemId)) || {};
  const r = await apiPost('/api/tasks', {
    share_url: url,
    save_path: state.quark.savePath || state.savePath,
    title: item.title || '',
    poster: item.poster || '',
  });
  if (!r.ok) {
    toast(r.error || '提交失败');
    if (r.status === 401) openQuarkLogin();
    return;
  }
  toast(r.created ? '已加入转存队列' : '这个资源已在队列或已完成');
  await refreshTasks();
  closeDetail();
  navigate('tasks');
}

function sourceHTML(item, src) {
  const st = src.type === 'quark' ? saveState(src.url) : null;
  return `<div class="source" data-source="${src.type}">
    <div class="source-ico ${src.type === 'quark' ? 'quark' : ''}">${icon(src.type === 'quark' ? 'quark' : 'folder')}</div>
    <div class="source-body">
      <div class="source-name">${esc(src.name)}
        ${src.demo ? '<span class="demo-tag">演示</span>' : ''}
        ${src.type === 'quark' ? '<span class="demo-tag" style="color:var(--accent);background:var(--accent-soft)">推荐</span>' : ''}
      </div>
      <div class="source-link">${src.title && src.title !== src.name ? esc(src.title) + ' · ' : ''}${esc(src.url)}</div>
    </div>
    <div class="source-actions">
      <button class="btn ghost small pressable" type="button" data-copy="${esc(src.url)}">${icon('copy')}<span>复制</span></button>
      ${src.type === 'quark'
        ? `<button class="btn primary small pressable" type="button" data-save="${esc(item.id)}" data-share="${esc(src.url)}" ${st.disabled ? 'disabled' : ''}>${icon(st.text === '已转存' ? 'check' : 'quark')}<span>${st.text}</span></button>`
        : `<button class="btn ghost small pressable" type="button" data-action="open-origin" data-url="${esc(src.url)}">${icon('external')}<span>打开</span></button>`}
    </div>
    <span class="source-progress" data-progress="${esc(item.id)}"></span>
  </div>`;
}

function detailHTML(item) {
  const related = (item.related && item.related.length)
    ? item.related
    : ITEMS.filter((i) => i.catId === item.catId && i.id !== item.id).slice(0, 6);
  indexItems(related);
  let sources;
  if (Array.isArray(item.sources)) {
    sources = item.sources;
  } else if (LIVE) {
    sources = null; // 先开详情，再异步补云盘列表
  } else {
    sources = [
      { type: 'quark', name: '夸克网盘', url: item.id === '137085' ? QUARK.share : `https://pan.quark.cn/s/${hashHex(item.id)}`, demo: item.demo },
      { type: 'ali', name: '阿里云盘', url: `https://www.aliyundrive.com/s/${hashHex(item.id + 'a')}`, demo: true },
      { type: 'baidu', name: '百度网盘', url: `https://pan.baidu.com/s/${hashHex(item.id + 'b')}`, demo: true },
    ];
  }
  const art = item.backdrop || item.poster;
  const meta = [
    item.rating ? `<span class="chip-glass amber">${icon('star')} ${item.rating}</span>` : '',
    item.year ? `<span class="chip-glass">${esc(item.year)}</span>` : '',
    item.cat ? `<span class="chip-glass">${esc(item.cat)}</span>` : '',
    item.area ? `<span class="chip-glass">${esc(item.area)}</span>` : '',
    item.remarks ? `<span class="chip-glass">${esc(item.remarks)}</span>` : '',
    ...(item.genres || []).map((g) => `<span class="chip-glass">${esc(g)}</span>`),
  ].join('');
  return `<article class="detail" role="dialog" aria-modal="true" aria-label="${esc(item.title)}">
    <div class="sheet-handle" aria-hidden="true"></div>
    <div class="detail-hero">
      <div class="detail-hero-bg" style="background-image:url('${esc(art)}')"></div>
      <button class="detail-close pressable" type="button" data-close aria-label="关闭">${icon('close')}</button>
    </div>
    <div class="detail-main">
      <div class="detail-poster" data-initial="${esc(item.title.slice(0, 1))}">
        <img src="${esc(item.poster || art)}" alt="${esc(item.title)}" onerror="this.closest('.detail-poster').classList.add('img-fail')">
      </div>
      <div class="detail-info">
        <h1>${esc(item.title)}</h1>
        <div class="detail-meta">${meta}</div>
        <p class="detail-desc">${esc(item.desc || '正在读取简介…')}</p>
        <div class="detail-actions">${detailActionsHTML(item, sources)}</div>
      </div>
    </div>
    <section class="sources">
      <h2>云盘资源 ${sources ? `<span>${sources.length}</span>` : ''}</h2>
      ${sources
        ? (sources.length ? sources.map((s) => sourceHTML(item, s)).join('') : '<div class="source source-empty">暂未收录网盘链接</div>')
        : '<div class="source source-loading"><div class="source-ico">' + icon('quark') + '</div><div class="source-body"><div class="source-name">正在读取云盘资源…</div><div class="source-link">稍等，正在解析详情页</div></div></div>'}
    </section>
    <section class="related">
      <h2>相关影片</h2>
      <div class="poster-grid">${related.map(cardHTML).join('')}</div>
    </section>
  </article>`;
}

function syncBodyLock() {
  const locked = !!($('.detail-overlay') || $('.palette-overlay'));
  document.body.style.overflow = locked ? 'hidden' : '';
}

function openDetail(id, cardEl) {
  if ($('.detail-overlay')) return;
  const item = state.itemIndex.get(String(id)) || ITEMS.find((i) => i.id === id) || FEATURED;
  state.lastFocus = document.activeElement;
  const cardImg = cardEl ? $('.poster img', cardEl) : null;
  if (cardImg) cardImg.style.viewTransitionName = 'poster-morph';

  const apply = () => {
    const overlay = document.createElement('div');
    overlay.className = 'detail-overlay';
    overlay.innerHTML = detailHTML(item);
    $('#overlay-root').appendChild(overlay);

    const dp = $('.detail-poster img', overlay);
    if (dp) dp.style.viewTransitionName = 'poster-morph';
    // 旧快照已经拍下卡片海报；新快照里只保留详情海报，避免同名冲突
    if (cardImg) cardImg.style.viewTransitionName = '';

    overlay.addEventListener('click', (e) => {
      if (e.target === overlay) closeDetail();
    });
    attachDetail(overlay);
    if (LIVE) hydrateDetail(overlay, id);
    syncBodyLock();
    const close = $('.detail-close', overlay);
    if (close) close.focus({ preventScroll: true });
  };

  if (document.startViewTransition && !reducedMotion()) {
    const t = document.startViewTransition(apply);
    t.finished.finally(() => {
      if (cardImg) cardImg.style.viewTransitionName = '';
      const dp = $('.detail-poster img');
      if (dp) dp.style.viewTransitionName = '';
    });
  } else {
    apply();
  }
}

async function hydrateDetail(overlay, id) {
  try {
    const r = await fetch('/api/title/' + encodeURIComponent(id), { cache: 'no-store' });
    if (!r.ok) return;
    const d = await r.json();
    if (!d.ok || !d.item || !overlay.isConnected) return;
    const item = normalizeItem(d.item);
    const sources = Array.isArray(item.sources) ? item.sources : [];
    const sec = $('.sources', overlay);
    if (sec) {
      sec.innerHTML = `<h2>云盘资源 <span>${sources.length}</span></h2>` + (sources.length
        ? sources.map((s) => sourceHTML(item, s)).join('')
        : '<div class="source source-empty">暂未收录网盘链接</div>');
    }
    const rel = $('.related .poster-grid', overlay);
    if (rel && Array.isArray(item.related) && item.related.length) {
      indexItems(item.related);
      rel.innerHTML = item.related.map(cardHTML).join('');
    }
    const desc = $('.detail-desc', overlay);
    if (desc && item.desc) desc.textContent = item.desc;
    const actions = $('.detail-actions', overlay);
    if (actions) actions.innerHTML = detailActionsHTML(item, sources);
  } catch {
    // 详情补全失败时保留列表页已有信息，不打断阅读
  }
}

function replaceDetail(id) {
  const overlay = $('.detail-overlay');
  if (!overlay) { openDetail(id); return; }
  overlay.style.transition = 'opacity .15s ease';
  overlay.style.opacity = '0';
  setTimeout(() => {
    overlay.remove();
    syncBodyLock();
    openDetail(id);
  }, 160);
}

function closeDetail() {
  const overlay = $('.detail-overlay');
  if (!overlay) return;
  const detail = $('.detail', overlay);
  const mobile = matchMedia('(max-width: 640px)').matches;
  if (detail) {
    detail.style.animation = 'none';
    detail.style.transition = 'opacity .18s var(--ease-out), transform .18s var(--ease-out)';
    detail.style.opacity = '0';
    detail.style.transform = mobile ? 'translateY(100%)' : 'translateY(14px)';
  }
  overlay.style.transition = 'opacity .18s ease';
  overlay.style.opacity = '0';
  setTimeout(() => {
    overlay.remove();
    syncBodyLock();
    if (state.lastFocus && document.contains(state.lastFocus)) {
      try { state.lastFocus.focus({ preventScroll: true }); } catch {}
    }
  }, 180);
}

function attachDetail(overlay) {
  attachSheetDrag(overlay);

  // Focus trap
  overlay.addEventListener('keydown', (e) => {
    if (e.key !== 'Tab') return;
    const focusable = $$('a[href], button:not([disabled]), input, select, textarea, [tabindex]:not([tabindex="-1"])', overlay)
      .filter((el) => el.offsetParent !== null);
    if (!focusable.length) return;
    const first = focusable[0];
    const last = focusable[focusable.length - 1];
    if (e.shiftKey && document.activeElement === first) { e.preventDefault(); last.focus(); }
    else if (!e.shiftKey && document.activeElement === last) { e.preventDefault(); first.focus(); }
  });
}

function getTranslateY(el) {
  const t = getComputedStyle(el).transform;
  if (!t || t === 'none') return 0;
  try { return new DOMMatrixReadOnly(t).m42; } catch { return 0; }
}

function springTo(el, from, to, velocityPxPerMs) {
  let x = from;
  let v = velocityPxPerMs * 1000;
  let last = performance.now();
  const omega = (2 * Math.PI) / 0.32;
  const zeta = 0.88;
  el.style.transition = 'none';
  function frame(now) {
    const dt = Math.min(0.032, (now - last) / 1000);
    last = now;
    const steps = Math.max(1, Math.ceil(dt / 0.008));
    const h = dt / steps;
    for (let i = 0; i < steps; i++) {
      const a = -omega * omega * (x - to) - 2 * zeta * omega * v;
      v += a * h;
      x += v * h;
    }
    el.style.transform = `translateY(${x}px)`;
    if (Math.abs(x - to) < 0.4 && Math.abs(v) < 6) {
      el.style.transform = '';
      return;
    }
    requestAnimationFrame(frame);
  }
  requestAnimationFrame(frame);
}

function attachSheetDrag(overlay) {
  if (!matchMedia('(max-width: 640px)').matches) return;
  const detail = $('.detail', overlay);
  const handle = $('.sheet-handle', overlay);
  if (!detail || !handle) return;

  let startY = 0, startT = 0, lastY = 0, lastTime = 0, v = 0, dragging = false;

  handle.addEventListener('pointerdown', (e) => {
    dragging = true;
    startY = e.clientY;
    startT = getTranslateY(detail);
    lastY = e.clientY;
    lastTime = performance.now();
    v = 0;
    detail.style.animation = 'none';
    detail.style.transition = 'none';
    try { handle.setPointerCapture(e.pointerId); } catch {}
  });

  handle.addEventListener('pointermove', (e) => {
    if (!dragging) return;
    const now = performance.now();
    const dt = Math.max(1, now - lastTime);
    v = (e.clientY - lastY) / dt;
    lastY = e.clientY;
    lastTime = now;
    let y = startT + (e.clientY - startY);
    if (y < 0) y *= 0.25; // rubber band at the top
    detail.style.transform = `translateY(${y}px)`;
  });

  const end = () => {
    if (!dragging) return;
    dragging = false;
    const current = getTranslateY(detail);
    const projected = current + v * 260;
    if (projected > innerHeight * 0.28 || v > 0.55) closeDetail();
    else springTo(detail, current, 0, v);
  };

  handle.addEventListener('pointerup', end);
  handle.addEventListener('pointercancel', end);
}

/* ── Save simulation ──────────────────────────────────────── */

function simulateSave(id) {
  if (state.saved.has(id)) { toast('已经转存过了'); return; }
  const item = ITEMS.find((i) => i.id === id);
  if (!item) return;

  const task = {
    id: 't' + Date.now(),
    title: item.title,
    poster: item.poster,
    path: `${state.savePath}/${item.cat}`,
    status: 'running',
    progress: 0,
    time: '刚刚',
    size: item.remarks,
  };
  state.tasks.unshift(task);
  updateTaskBadge();
  if (state.view === 'tasks') renderTasks();

  const buttons = $$(`[data-save="${id}"]`);
  buttons.forEach((b) => {
    b.disabled = true;
    const s = $('span', b);
    if (s) s.textContent = '转存中…';
  });
  const progress = $(`[data-progress="${id}"]`);

  let p = 0;
  const timer = setInterval(() => {
    p = Math.min(100, p + 4 + Math.random() * 9);
    task.progress = Math.round(p);
    if (progress) progress.style.width = p + '%';
    updateTaskProgress(task);
    if (p >= 100) {
      clearInterval(timer);
      task.status = 'success';
      task.progress = 100;
      state.saved.add(id);
      updateTaskBadge();
      updateTaskProgress(task, true);
      if (state.view === 'tasks') renderTasks();
      buttons.forEach((b) => {
        b.disabled = false;
        const s = $('span', b);
        if (s) s.textContent = '已转存';
      });
      if (progress) progress.style.width = '100%';
      toast(`已转存到 ${state.savePath}`, { action: '查看任务', onAction: () => navigate('tasks') });
    }
  }, 260);
}

function updateTaskProgress(task, force = false) {
  const row = $(`[data-task="${task.id}"]`);
  if (!row) return;
  const bar = $('.task-bar i', row);
  if (bar) bar.style.width = task.progress + '%';
  const pct = $('.task-actions span', row);
  if (pct && task.status === 'running') pct.textContent = task.progress + '%';
  if (force || row.dataset.status !== task.status) {
    row.dataset.status = task.status;
    if (state.view === 'tasks') renderTasks();
  }
}

function retryTask(id) {
  const t = state.tasks.find((x) => x.id === id);
  if (!t) return;
  t.status = 'running';
  t.progress = 0;
  t.time = '刚刚';
  updateTaskBadge();
  if (state.view === 'tasks') renderTasks();
  let p = 0;
  const timer = setInterval(() => {
    p = Math.min(100, p + 5 + Math.random() * 11);
    t.progress = Math.round(p);
    updateTaskProgress(t);
    if (p >= 100) {
      clearInterval(timer);
      t.status = 'success';
      t.progress = 100;
      updateTaskBadge();
      updateTaskProgress(t, true);
      if (state.view === 'tasks') renderTasks();
      toast(`${t.title} 已转存完成`);
    }
  }, 300);
}

function updateTaskBadge() {
  const running = state.tasks.filter((t) => t.status === 'running' || t.status === 'queued').length;
  const badge = $('#task-badge');
  if (badge) { badge.hidden = running === 0; badge.textContent = running; }
  const dot = $('#tab-dot');
  if (dot) dot.classList.toggle('show', running > 0);
  const pill = $('#running-pill');
  if (pill) pill.hidden = running === 0;
  const rt = $('#running-text');
  if (rt) rt.textContent = `转存中 ${running}`;
}

/* ── Search palette ───────────────────────────────────────── */

let searchSeq = 0;
let searchTimer = null;

function searchMatches(q) {
  const query = q.trim().toLowerCase();
  if (!query) return ITEMS.slice(0, 6);
  return ITEMS.filter((i) => {
    const hay = [i.title, i.cat, i.area, ...(i.actors || []), ...(i.genres || [])].join(' ').toLowerCase();
    return hay.includes(query);
  }).slice(0, 8);
}

function renderSearchList(items, q) {
  state.searchResults = items;
  indexItems(items);
  const box = $('#search-results');
  if (!box) return;
  if (!items.length) {
    box.innerHTML = `<div class="palette-empty">没有找到「${esc(q)}」<br>试试片名、演员或类型。</div>`;
    return;
  }
  box.innerHTML = items.map((item, idx) => {
    const meta = [item.year, item.cat, item.area].filter(Boolean).map(esc).join(' · ');
    return `<div class="palette-item ${idx === state.searchIndex ? 'active' : ''}" data-result="${esc(item.id)}" role="option" aria-selected="${idx === state.searchIndex}">
      <img src="${esc(item.poster)}" alt="">
      <div class="pi-body">
        <div class="pi-title">${esc(item.title)}</div>
        <div class="pi-meta">${meta}</div>
      </div>
      <span class="pi-enter">↵</span>
    </div>`;
  }).join('');
}

function renderSearchResults(q) {
  renderSearchList(searchMatches(q), q);
}

function scheduleLiveSearch(q) {
  clearTimeout(searchTimer);
  if (!LIVE || !q.trim()) {
    searchSeq++;
    renderSearchResults(q);
    return;
  }
  const seq = ++searchSeq;
  searchTimer = setTimeout(async () => {
    try {
      const r = await fetch('/api/search?q=' + encodeURIComponent(q), { cache: 'no-store' });
      const d = await r.json();
      if (seq !== searchSeq || !d.ok || !Array.isArray(d.items)) return;
      renderSearchList(d.items.map(normalizeItem), q);
    } catch {
      // 搜索失败时保留上一次结果
    }
  }, 220);
}

function moveSearch(delta) {
  const n = state.searchResults.length;
  if (!n) return;
  state.searchIndex = (state.searchIndex + delta + n) % n;
  $$('.palette-item').forEach((el, idx) => {
    el.classList.toggle('active', idx === state.searchIndex);
    el.setAttribute('aria-selected', String(idx === state.searchIndex));
  });
  const active = $('.palette-item.active');
  if (active) active.scrollIntoView({ block: 'nearest' });
}

function openSearch() {
  if ($('.palette-overlay')) return;
  const overlay = document.createElement('div');
  overlay.className = 'palette-overlay';
  overlay.innerHTML = `<div class="palette" role="dialog" aria-modal="true" aria-label="搜索">
    <div class="palette-input">
      ${icon('search')}
      <input id="search-input" type="search" placeholder="搜索片名、演员、类型…" autocomplete="off" spellcheck="false" aria-label="搜索">
      <kbd>ESC</kbd>
    </div>
    <div class="palette-results" id="search-results" role="listbox"></div>
    <div class="palette-foot"><span>↑↓ 选择</span><span>↵ 打开</span><span>esc 关闭</span><span style="margin-left:auto">${ITEMS.length} 部影片</span></div>
  </div>`;
  $('#overlay-root').appendChild(overlay);
  overlay.addEventListener('click', (e) => { if (e.target === overlay) closeSearch(); });

  const input = $('#search-input');
  input.focus();
  input.addEventListener('input', () => {
    state.searchIndex = 0;
    scheduleLiveSearch(input.value);
  });
  input.addEventListener('keydown', (e) => {
    if (e.key === 'ArrowDown') { e.preventDefault(); moveSearch(1); }
    else if (e.key === 'ArrowUp') { e.preventDefault(); moveSearch(-1); }
    else if (e.key === 'Enter') {
      e.preventDefault();
      const item = state.searchResults[state.searchIndex];
      if (item) { closeSearch(); openDetail(item.id); }
    }
  });
  renderSearchResults('');
  syncBodyLock();
}

function closeSearch() {
  const overlay = $('.palette-overlay');
  if (!overlay) return;
  overlay.remove();
  syncBodyLock();
}

/* ── Toast ────────────────────────────────────────────────── */

function toast(message, { action, onAction } = {}) {
  const root = $('#toast-root');
  const el = document.createElement('div');
  el.className = 'toast';
  el.innerHTML = `<span class="ico">${icon('check')}</span><span>${esc(message)}</span>${action ? `<button type="button">${esc(action)}</button>` : ''}`;
  root.appendChild(el);
  if (action) {
    $('button', el).addEventListener('click', () => { onAction?.(); el.remove(); });
  }
  setTimeout(() => {
    el.style.transition = 'opacity .2s ease, translate .2s ease';
    el.style.opacity = '0';
    el.style.translate = '0 6px';
    setTimeout(() => el.remove(), 220);
  }, 3200);
}

/* ── Theme / reduced motion ───────────────────────────────── */

function setTheme(theme) {
  state.theme = theme;
  document.documentElement.dataset.theme = theme;
  try { localStorage.setItem('ouying-theme', theme); } catch {}
  updateThemeIcon();
  if (state.view === 'settings') renderSettings();
}

function updateThemeIcon() {
  const btn = $('[data-action="theme"]');
  if (!btn) return;
  const span = $('[data-icon]', btn) || btn;
  span.innerHTML = icon(state.theme === 'dark' ? 'sun' : 'moon');
}

function setReduced(on) {
  state.reduced = on;
  document.documentElement.dataset.reduced = on ? '1' : '0';
  try { localStorage.setItem('ouying-reduced', on ? '1' : '0'); } catch {}
  if (state.view === 'settings') renderSettings();
}

/* ── Global events ────────────────────────────────────────── */

document.addEventListener('pointerdown', (e) => {
  const el = e.target.closest('.pressable');
  if (el && !el.disabled) el.classList.add('is-pressed');
});
['pointerup', 'pointercancel'].forEach((ev) => {
  document.addEventListener(ev, () => {
    $$('.pressable.is-pressed').forEach((el) => el.classList.remove('is-pressed'));
  });
});

document.addEventListener('click', (e) => {
  const open = e.target.closest('[data-open]');
  if (open) {
    e.preventDefault();
    const id = open.dataset.open;
    if (open.closest('.detail-overlay')) replaceDetail(id);
    else openDetail(id, open.closest('.card'));
    return;
  }

  const nav = e.target.closest('[data-nav]');
  if (nav) { e.preventDefault(); navigate(nav.dataset.nav); return; }

  const browse = e.target.closest('[data-browse]');
  if (browse) { e.preventDefault(); state.cat = browse.dataset.browse; state.page = 1; navigate('browse'); return; }

  const cat = e.target.closest('[data-cat]');
  if (cat) {
    state.cat = cat.dataset.cat;
    state.page = 1;
    state.filters = { genre: '全部', year: '全部', letter: '全部', sort: '时间' };
    renderBrowse();
    return;
  }

  const page = e.target.closest('[data-page]');
  if (page && !page.disabled) {
    state.page = Number(page.dataset.page);
    renderBrowse();
    window.scrollTo({ top: 0, behavior: reducedMotion() ? 'auto' : 'smooth' });
    return;
  }

  const chip = e.target.closest('[data-filter]');
  if (chip) {
    state.filters[chip.dataset.filter] = chip.dataset.value;
    state.page = 1;
    renderBrowse();
    return;
  }

  const scrollBtn = e.target.closest('[data-scroll]');
  if (scrollBtn) {
    const track = $('.rail-track', scrollBtn.closest('.rail-wrap'));
    if (track) track.scrollBy({ left: Number(scrollBtn.dataset.scroll) * track.clientWidth * 0.82, behavior: reducedMotion() ? 'auto' : 'smooth' });
    return;
  }

  const copy = e.target.closest('[data-copy]');
  if (copy) { e.preventDefault(); copyText(copy.dataset.copy); return; }

  const save = e.target.closest('[data-save]');
  if (save && !save.disabled) {
    submitSave(save.dataset.save, save.dataset.share || '');
    return;
  }

  const retry = e.target.closest('[data-retry]');
  if (retry) {
    if (LIVE) retryTaskLive(retry.dataset.retry);
    else retryTask(retry.dataset.retry);
    return;
  }

  const cancel = e.target.closest('[data-cancel]');
  if (cancel) {
    if (LIVE) cancelTaskLive(cancel.dataset.cancel);
    return;
  }

  const del = e.target.closest('[data-delete]');
  if (del) { deleteTaskRecord(del.dataset.delete); return; }

  const taskFilter = e.target.closest('[data-task-filter]');
  if (taskFilter) { state.taskFilter = taskFilter.dataset.taskFilter; renderTasks(); return; }

  const result = e.target.closest('[data-result]');
  if (result) {
    const id = result.dataset.result;
    closeSearch();
    closeDetail();
    setTimeout(() => openDetail(id), 180);
    return;
  }

  const close = e.target.closest('[data-close]');
  if (close) { closeDetail(); return; }

  const themeSet = e.target.closest('[data-theme-set]');
  if (themeSet) { setTheme(themeSet.dataset.themeSet); return; }

  const action = e.target.closest('[data-action]');
  if (action) {
    const a = action.dataset.action;
    if (a === 'search') { openSearch(); }
    else if (a === 'theme') { setTheme(state.theme === 'dark' ? 'light' : 'dark'); }
    else if (a === 'reduced') { setReduced(!state.reduced); }
    else if (a === 'clear-filters') { state.filters = { genre: '全部', year: '全部', letter: '全部', sort: '时间' }; state.page = 1; state.browse.key = ''; renderBrowse(); }
    else if (a === 'retry-browse') { state.browse.key = ''; state.browse.seq = (state.browse.seq || 0) + 1; renderBrowse(); }
    else if (a === 'clear-tasks') { clearTaskRecords(); }
    else if (a === 'quark-login') { openQuarkLogin(); }
    else if (a === 'quark-check') { checkQuark(); }
    else if (a === 'quark-logout') { logoutQuark(); }
    else if (a === 'clear-cache') {
      if (!LIVE) { toast('本地演示缓存已清理'); }
      else {
        apiPost('/api/cache/clear', {}).then((r) => {
          if (!r.ok) { toast(r.error || '清理失败'); return; }
          state.cacheBytes = 0;
          const el = $('#cache-size');
          if (el) el.textContent = '0 B';
          toast(`缓存已清理 · ${formatBytes(r.freed || 0)}`);
        });
      }
    }
    else if (a === 'open-quark') { window.open('https://pan.quark.cn/', '_blank', 'noopener'); }
    else if (a === 'open-origin') {
      const url = action.dataset.url;
      if (url) window.open(url, '_blank', 'noopener');
      toast('已打开原页');
    }
  }
});

document.addEventListener('change', async (e) => {
  if (e.target.id === 'save-path') {
    const value = e.target.value.trim() || QUARK.savePath;
    state.savePath = value;
    state.quark.savePath = value;
    if (LIVE) {
      const r = await apiPost('/api/settings', { savePath: value });
      if (!r.ok) { toast(r.error || '保存失败'); return; }
    }
    toast('默认保存目录已更新');
  }
});

document.addEventListener('keydown', (e) => {
  if ((e.key === 'Enter' || e.key === ' ') && e.target.matches('[data-nav][role="button"]')) {
    e.preventDefault();
    navigate(e.target.dataset.nav);
    return;
  }
  const typing = /^(INPUT|TEXTAREA|SELECT)$/.test(e.target.tagName) || e.target.isContentEditable;
  if (e.key === 'Escape') {
    if ($('.login-overlay')) { closeQuarkLogin(); return; }
    if ($('.palette-overlay')) { closeSearch(); return; }
    if ($('.detail-overlay')) { closeDetail(); return; }
  }
  if ((e.metaKey || e.ctrlKey) && e.key.toLowerCase() === 'k') {
    e.preventDefault();
    openSearch();
    return;
  }
  if (e.key === '/' && !typing) {
    e.preventDefault();
    openSearch();
  }
});

/* ── Ticker for the demo task ─────────────────────────────── */

setInterval(() => {
  let changed = false;
  state.tasks.forEach((t) => {
    if (t.status === 'running' && t.id === 't1' && t.progress < 100) {
      t.progress = Math.min(100, t.progress + 1.6);
      if (t.progress >= 100) {
        t.status = 'success';
        t.progress = 100;
        changed = true;
        toast(`${t.title} 已转存完成`);
      }
      updateTaskProgress(t);
    }
  });
  if (changed) {
    updateTaskBadge();
    if (state.view === 'tasks') renderTasks();
  }
}, 2500);

/* ── Init ─────────────────────────────────────────────────── */

async function init() {
  $$('[data-icon]').forEach((el) => { el.innerHTML = icon(el.dataset.icon); });

  try {
    const t = localStorage.getItem('ouying-theme');
    if (t === 'light' || t === 'dark') state.theme = t;
    if (localStorage.getItem('ouying-reduced') === '1') state.reduced = true;
  } catch {}

  document.documentElement.dataset.theme = state.theme;
  document.documentElement.dataset.reduced = state.reduced ? '1' : '0';
  state.csrf = readCookie('ouying_csrf');
  updateThemeIcon();
  renderLoading();

  const live = await loadHome();
  if (!live) {
    localHome();
    state.tasks = JSON.parse(JSON.stringify(TASKS));
    toast('未连接后端，显示本地演示数据');
  }
  renderView();
  updateTaskBadge();
  updateQuarkUI();
  if (live) {
    await refreshTasks();
    setInterval(refreshTasks, 2500);
  }
}

init();
