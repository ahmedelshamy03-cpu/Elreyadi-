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
  for (const n of names) {
    const o = document.createElement('option');
    o.value = n; o.textContent = n;
    srcSel.appendChild(o);
  }
  srcSel.onchange = () => { activeSource = srcSel.value; render(); };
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
  for (const i of list.slice(0, 150)) {
    const a = document.createElement('a');
    a.className = 'card';
    a.href = i.l;
    a.target = '_blank';
    a.rel = 'noopener noreferrer';
    a.innerHTML =
      `<div class="meta"><span class="src"></span><span class="time"></span></div>` +
      `<h2></h2><p></p><span class="read">اقرأ من المصدر ←</span>`;
    a.querySelector('.src').textContent = i.src;
    a.querySelector('.time').textContent = relTime(i.ts);
    a.querySelector('h2').textContent = i.t;
    a.querySelector('p').textContent = i.s;
    feedEl.appendChild(a);
  }
}

async function load() {
  try {
    const r = await fetch('data.json?ts=' + Date.now());
    const data = await r.json();
    ITEMS = data.items || [];
    const gen = new Date(data.generated);
    updatedEl.textContent = 'آخر تحديث: ' + gen.toLocaleTimeString('ar-EG', { hour: '2-digit', minute: '2-digit' });
    renderChips(); renderSources(); render();
  } catch (e) {
    feedEl.innerHTML = '<p class="empty">تعذر تحميل الأخبار. تحقق من الاتصال.</p>';
  }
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
