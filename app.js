/* El Reyadi prototype - front end */
const SECTIONS = [
  { id: 'all',     label: 'الكل',            kw: null },
  { id: 'ahly',    label: 'الأهلي',          kw: /الأهلي|الاهلي|ahl(y|i)|al\s?ahly/i },
  { id: 'zamalek', label: 'الزمالك',         kw: /الزمالك|zamalek/i },
  { id: 'egypt',   label: 'منتخب مصر',       kw: /منتخب مصر|المنتخب المصري|الفراعنة|محمد صلاح|صلاح/i },
  { id: 'africa',  label: 'أفريقيا',         kw: /أفريقيا|افريقيا|الكاف|دوري أبطال أفريقيا|كأس الأمم/i },
  { id: 'world',   label: 'أوروبا والعالم',  kw: /دوري أبطال أوروبا|الدوري الإنجليزي|الدوري الإسباني|الدوري الإيطالي|الدوري الألماني|الدوري الفرنسي|ريال مدريد|برشلونة|ليفربول|مانشستر|باريس|بايرن|يوفنتوس|champions league|premier league|la liga|serie a|bundesliga/i },
];

let ITEMS = [];
let activeSection = 'all';
let activeSource = '';
let LIMIT = 150;
let ARCHIVE_DAYS = [];
let archiveIdx = 0;

const feedEl = document.getElementById('feed');
const chipsEl = document.getElementById('chips');
const srcSel = document.getElementById('srcSel');
const updatedEl = document.getElementById('updated');
const emptyEl = document.getElementById('empty');

function relTime(iso) {
  if (!iso) return '';
  const d = new Date(iso), now = new Date();
  const m = Math.max(0, Math.round((now - d) / 60000));
  if (m < 1) return 'الآن';
  if (m < 60) return `منذ ${m} د`;
  const h = Math.round(m / 60);
  if (h < 24) return `منذ ${h} س`;
  const days = Math.round(h / 24);
  return `منذ ${days} يوم`;
}

function renderChips() {
  chipsEl.innerHTML = '';
  for (const s of SECTIONS) {
    const b = document.createElement('button');
    b.className = 'chip' + (s.id === activeSection ? ' on' : '');
    b.textContent = s.label;
    b.onclick = () => { activeSection = s.id; renderChips(); render(); };
    chipsEl.appendChild(b);
  }
}

function renderSources() {
  const names = [...new Set(ITEMS.map(i => i.src))].sort();
  srcSel.innerHTML = '<option value="">كل المصادر</option>';
  for (const n of names) {
    const o = document.createElement('option');
    o.value = n; o.textContent = n;
    srcSel.appendChild(o);
  }
  if (activeSource && names.indexOf(activeSource) >= 0) srcSel.value = activeSource;
  srcSel.onchange = () => { activeSource = srcSel.value; LIMIT = 150; render(); };
}

function render() {
  const sec = SECTIONS.find(s => s.id === activeSection);
  let list = ITEMS.filter(i =>
    (!activeSource || i.src === activeSource) &&
    (!sec.kw || sec.kw.test(i.t + ' ' + i.s))
  );
  if (!activeSource) {
    // round-robin across sources so no single source floods the top
    const buckets = new Map();
    for (const i of list) {
      if (!buckets.has(i.src)) buckets.set(i.src, []);
      buckets.get(i.src).push(i);
    }
    const merged = [];
    let added = true;
    while (added) {
      added = false;
      for (const b of buckets.values()) {
        if (b.length) { merged.push(b.shift()); added = true; }
      }
    }
    list = merged;
  }
  feedEl.innerHTML = '';
  emptyEl.hidden = list.length > 0;
  for (const i of list.slice(0, LIMIT)) {
    const a = document.createElement('a');
    a.className = 'card';
    a.href = i.l;
    a.target = '_blank';
    a.rel = 'noopener noreferrer';
    a.innerHTML =
      `<div class="thumb"><img loading="lazy" alt=""></div>` +
      `<div class="body"><div class="meta"><span class="src"></span><span class="time"></span></div>` +
      `<h2></h2><p></p><span class="read">اقرأ من المصدر ←</span></div>`;
    const img = a.querySelector('img');
    if (i.img) { img.src = i.img; } else { img.src = 'icon-192.png'; img.classList.add('ph'); }
    img.onerror = () => { img.onerror = null; img.src = 'icon-192.png'; img.classList.add('ph'); };
    a.querySelector('.src').textContent = i.src;
    a.querySelector('.time').textContent = relTime(i.ts);
    a.querySelector('h2').textContent = i.t;
    a.querySelector('p').textContent = i.s;
    feedEl.appendChild(a);
  }
  if (moreWrap) moreWrap.hidden = !(list.length > LIMIT || archiveIdx < ARCHIVE_DAYS.length);
}

/* matches view */
const matchesEl = document.getElementById('matches');
const vNews = document.getElementById('vNews');
const vMatches = document.getElementById('vMatches');
let FIXTURES = null;
let fixturesLoading = false;

function setView(v) {
  vNews.classList.toggle('on', v === 'news');
  vMatches.classList.toggle('on', v === 'matches');
  const news = v === 'news';
  chipsEl.style.display = news ? '' : 'none';
  document.querySelector('.toolbar').style.display = news ? '' : 'none';
  feedEl.hidden = !news; emptyEl.hidden = true;
  matchesEl.hidden = news;
  if (!news) loadFixtures();
}
vNews.onclick = () => setView('news');
vMatches.onclick = () => setView('matches');

const FAV = /^(الأهلي|الزمالك|منتخب مصر)$/;

function fmtKickoff(iso) {
  const d = new Date(iso);
  const today = new Date();
  const sameDay = d.toDateString() === today.toDateString();
  const t = d.toLocaleTimeString('ar-EG', { hour: 'numeric', minute: '2-digit' });
  if (sameDay) return 'اليوم ' + t;
  const dm = d.toLocaleDateString('ar-EG', { weekday: 'long', day: 'numeric', month: 'long' });
  return dm + ' ' + t;
}

function renderFixtures() {
  matchesEl.innerHTML = '';
  if (!FIXTURES || !FIXTURES.competitions.length) {
    matchesEl.innerHTML = '<p class="empty">لا توجد مباريات مجدولة حالياً.</p>';
    return;
  }
  for (const comp of FIXTURES.competitions) {
    const box = document.createElement('section');
    box.className = 'comp';
    const h = document.createElement('h3');
    h.textContent = comp.name;
    box.appendChild(h);
    for (const m of comp.matches) {
      const row = document.createElement('div');
      row.className = 'match';
      if (FAV.test(m.home) || FAV.test(m.away)) row.classList.add('fav');
      let mid, status = '';
      if (m.state === 'pre') {
        mid = `<span class="kickoff">${fmtKickoff(m.time)}</span>`;
      } else if (m.state === 'in') {
        mid = `<span class="score live">${m.homeScore ?? ''} - ${m.awayScore ?? ''}</span>`;
        status = `<span class="status live">جارية</span>`;
      } else {
        mid = `<span class="score">${m.homeScore ?? ''} - ${m.awayScore ?? ''}</span>`;
        status = `<span class="status">انتهت</span>`;
      }
      row.innerHTML =
        `<span class="side h"></span>` +
        `<span class="mid">${mid}${status}</span>` +
        `<span class="side a"></span>`;
      row.querySelector('.side.h').textContent = m.home;
      row.querySelector('.side.a').textContent = m.away;
      box.appendChild(row);
    }
    matchesEl.appendChild(box);
  }
}

async function loadFixtures() {
  if (FIXTURES || fixturesLoading) return;
  fixturesLoading = true;
  matchesEl.innerHTML = '<p class="empty">جاري تحميل المباريات…</p>';
  try {
    const r = await fetch('fixtures.json?ts=' + Date.now());
    FIXTURES = await r.json();
  } catch (e) {
    matchesEl.innerHTML = '<p class="empty">تعذر تحميل المباريات الآن.</p>';
  }
  fixturesLoading = false;
  renderFixtures();
}

if (location.search.indexOf('view=matches') >= 0) setView('matches');

async function load() {
  try {
    const r = await fetch('data.json?ts=' + Date.now());
    const data = await r.json();
    ITEMS = data.items || [];
    ARCHIVE_DAYS = data.archive || [];
    const gen = new Date(data.generated);
    updatedEl.textContent = 'آخر تحديث: ' + gen.toLocaleTimeString('ar-EG', { hour: '2-digit', minute: '2-digit' });
    renderChips(); renderSources(); render();
  } catch (e) {
    feedEl.innerHTML = '<p class="empty">تعذر تحميل الأخبار. تحقق من الاتصال.</p>';
  }
}

/* archive paging */
const moreWrap = document.getElementById('moreWrap');
const moreBtn = document.getElementById('moreBtn');
if (moreBtn) {
  moreBtn.onclick = async () => {
    moreBtn.disabled = true;
    moreBtn.textContent = 'جاري التحميل…';
    const sec = SECTIONS.find(s => s.id === activeSection);
    const visible = ITEMS.filter(i =>
      (!activeSource || i.src === activeSource) &&
      (!sec.kw || sec.kw.test(i.t + ' ' + i.s))
    );
    if (visible.length > LIMIT) {
      LIMIT += 150;
    }
    if (archiveIdx < ARCHIVE_DAYS.length) {
      let added = 0;
      while (added < 40 && archiveIdx < ARCHIVE_DAYS.length) {
        const day = ARCHIVE_DAYS[archiveIdx++];
        try {
          const r = await fetch('archive/' + day + '.json?ts=' + Date.now());
          const d = await r.json();
          const more = d.items || [];
          ITEMS = ITEMS.concat(more);
          added += more.length;
        } catch (e) { break; }
      }
      LIMIT += added;
      renderSources();
    }
    moreBtn.textContent = 'تحميل أخبار أقدم';
    moreBtn.disabled = false;
    render();
  };
}

/* dark mode */
const themeBtn = document.getElementById('themeBtn');
function applyTheme(t) {
  document.body.classList.toggle('dark', t === 'dark');
  themeBtn.textContent = t === 'dark' ? '☀️' : '🌙';
  localStorage.setItem('theme', t);
}
themeBtn.onclick = () => applyTheme(document.body.classList.contains('dark') ? 'light' : 'dark');
applyTheme(localStorage.getItem('theme') || (matchMedia('(prefers-color-scheme: dark)').matches ? 'dark' : 'light'));

/* PWA install */
let deferredPrompt = null;
const installBtn = document.getElementById('installBtn');
window.addEventListener('beforeinstallprompt', e => {
  e.preventDefault();
  deferredPrompt = e;
  installBtn.hidden = false;
});
installBtn.onclick = async () => {
  if (!deferredPrompt) return;
  deferredPrompt.prompt();
  await deferredPrompt.userChoice;
  deferredPrompt = null;
  installBtn.hidden = true;
};

if ('serviceWorker' in navigator) {
  navigator.serviceWorker.register('sw.js').catch(() => {});
}

load();
