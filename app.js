/* El Reyadi prototype - front end */
/* four sections: مصر / إفريقيا / عرب / عالم */
const SECTIONS = [
  { id: 'egypt',  label: 'مصر' },
  { id: 'africa', label: 'إفريقيا' },
  { id: 'arab',   label: 'عرب' },
  { id: 'world',  label: 'عالم' },
];

/* Egyptian clubs and Egyptian football terms: any hit means مصر */
const RE_EGY = /الزمالك|بيراميدز|المصري البورسعيدي|الإسماعيلي|الاسماعيلي|الاتحاد السكندري|سموحة|مودرن سبورت|فيوتشر|الجونة|إنبي|فاركو|سيراميكا|حرس الحدود|طلائع الجيش|المقاولون|البنك الأهلي|بلدية المحلة|وادي دجلة|أسوان|غزل المحلة|النجوم|الداخلية|بتروجت|منتخب مصر|المنتخب المصري|الفراعنة|الدوري المصري|كأس مصر|السوبر المصري|الجبلاية|اتحاد الكرة|محمد صلاح|عمر مرموش|حمدي فتحي|تريزيجيه|حسام حسن|محمد الشناوي|إمام عاشور|كهربا|مصطفى محمد|محمد النني|أحمد حجازي|رمضان صبحي|الأهلي المصري|نادي الأهلي|القلعة الحمراء/;
/* "الأهلي" alone can be the Egyptian or the Saudi club */
const RE_AHLY = /الأهلي|الاهلي|أهلاوي|الأهلاوية/;
/* continent: CAF competitions, African countries (Arab African countries included) */
const RE_AFRICA = /الكاف|دوري أبطال أفريقيا|دوري أبطال افريقيا|كأس الكونفدرالية|الكونفدرالية|كأس الأمم الأفريقية|كأس الأمم الافريقية|أمم أفريقيا|أمم افريقيا|أفريقيا|افريقيا|الأفريقي|الإفريقي|السنغال|السنغالي|نيجيريا|غانا|الكاميرون|كوت ديفوار|مالي|غينيا|الكونغو|زامبيا|أنجولا|جنوب أفريقيا|إثيوبيا|كينيا|أوغندا|تنزانيا|بوركينا فاسو|النيجر|موزمبيق|مدغشقر|بنين|التوغو|الجابون|الرأس الأخضر|المغرب|المغربي|الوداد|الرجاء|الجيش الملكي|المغرب التطواني|الجزائر|الجزائري|مولودية|شباب بلوزداد|وفاق سطيف|التونسي|تونس|الترجي|النجم الساحلي|الصفاقسي|الليبي|ليبيا|الأهلي طرابلس|السودان|السوداني|المريخ|الهلال السوداني|موريتانيا|الصومال|جيبوتي|جزر القمر/;
/* Arab world outside Africa: Gulf, Levant, Iraq, Yemen */
const RE_ARAB = /السعودي|السعودية|الهلال|النصر|الاتفاق|الفتح|التعاون|ضمك|الخليج|القادسية|الشباب|دوري روشن|كأس الملك|الإمارات|الإماراتي|دوري أدنوك|العين|الوصل|شباب الأهلي|الجزيرة|الشارقة|الوحدة|بني ياس|قطر|القطري|الدحيل|السد|الريان|الغرافة|الوكرة|العربي|دوري نجوم|الكويت|الكويتي|العماني|البحرين|البحريني|الأردن|الأردني|الفيصلي|الوحدات|العراق|العراقي|الزوراء|القوة الجوية|الشرطة|سوريا|السوري|لبنان|اللبناني|النجمة|العهد|فلسطين|الفلسطيني|اليمن|اليمني|كأس الخليج|خليجي|كأس العرب|دوري أبطال العرب|البطولة العربية|المنتخب السعودي|المنتخب القطري|المنتخب الإماراتي|المنتخب العراقي|المنتخب الأردني|أسود الأطلس|نسور قرطاج|محاربو الصحراء/;
const RE_WORLD = /أوروبا|الأوروبي|دوري أبطال أوروبا|الدوري الإنجليزي|البريميرليج|الدوري الإسباني|الليجا|الدوري الإيطالي|الكالتشيو|الدوري الألماني|البوندسليجا|الدوري الفرنسي|ريال مدريد|برشلونة|ليفربول|مانشستر|أرسنال|تشيلسي|توتنهام|نيوكاسل|بايرن|دورتموند|يوفنتوس|ميلان|إنتر|نابولي|روما|بولونيا|باريس سان جيرمان|مارسيليا|أتلتيكو|إشبيلية|فالنسيا|بنفيكا|بورتو|أياكس|رونالدو|ميسي|نيمار|مبابي|فيفا|كأس العالم|المونديال|اليورو|الأرجنتين|البرازيل|أوروجواي|كولومبيا|المكسيك|الولايات المتحدة|اليابان|كوريا|أستراليا|نيوزيلندا|التنس|أولمبياد|فورمولا|NBA|الدوري الأمريكي|إنتر ميامي|الهند|الصين|إنجلترا|إسبانيا|إيطاليا|ألمانيا|فرنسا|البرتغال|هولندا|بلجيكا|كرواتيا|صربيا|بولندا|السويد|النرويج|الدنمارك|سويسرا|النمسا|تركيا|روسيا|أوكرانيا|اليونان|اسكتلندا|أيرلندا|فنلندا|التشيك|المجر|رومانيا|بلغاريا|الكرة الذهبية|دوري الأمم|تصفيات كأس العالم|بطولة أوروبا|الدوري التركي|الدوري البرتغالي|الدوري الهولندي|premier league|champions league|la liga|serie a|bundesliga|ligue 1|world cup|european|guardian|90min/i;

const AFRICAN_ARAB_SRC = /المغربي|هسبريس|الجزائر|الجزائري|التونسي|تونس|اللبناني|السودان|ليبيا|موريتانيا|النهار اللبنانية/;
const ARAB_SRC = /السعودي|السعودية|عربي|عربية|الخليج|الإمارات|قطر|الكويت|العراق|الأردن|سوريا|فلسطين|اليمن|البحرين|عمان/;
const EGY_SRC = /فيتو|اليوم السابع|يلا كورة|مصراوي|الوطن|الشروق|التحرير|صدى البلد|المصري اليوم|أخبار اليوم|الجمهورية|الأهرام|ملاعب|كورة|الميدان|مبتدا|بصراحة|الزمالك|بيراميدز|الإسماعيلي|الأهلي/;
const WORLD_SRC = /Guardian|90min|BBC|ESPN|Sky Sports|Reuters|Goal|Marca/;

function sourceRegion(src) {
  if (AFRICAN_ARAB_SRC.test(src)) return 'africa';
  if (ARAB_SRC.test(src)) return 'arab';
  if (EGY_SRC.test(src)) return 'egypt';
  if (WORLD_SRC.test(src)) return 'world';
  return null;
}

/* Egypt first, then Africa, then the Arab world, then the rest.
   Anything with no signal falls back to its source's region, then to مصر. */
function sectionOf(item) {
  const t = (item.t || '') + ' ' + (item.s || '');
  const src = item.src || '';
  const sr = item.reg || sourceRegion(src);
  if (RE_EGY.test(t)) return 'egypt';
  if (RE_AHLY.test(t)) {
    if (sr === 'arab' || sr === 'africa') return sr;
    return 'egypt';
  }
  if (RE_AFRICA.test(t)) return 'africa';
  if (RE_ARAB.test(t)) return 'arab';
  if (RE_WORLD.test(t)) return 'world';
  if (sr) return sr;
  return t.indexOf('مصر') >= 0 ? 'egypt' : 'world';
}

let ITEMS = [];
let activeSection = 'egypt';
let activeSource = '';
let LIMIT = 150;
let ARCHIVE_DAYS = [];
let archiveIdx = 0;

const feedEl = document.getElementById('feed');
const listEl = document.getElementById('list');
const scrollEl = document.getElementById('scroll');
const leadWrap = document.getElementById('leadWrap');
const leadEl = document.getElementById('lead');
const leadLabel = document.getElementById('leadLabel');
const chipsEl = document.getElementById('chips');
const chipsTrack = document.getElementById('chipsTrack');
const srcSel = document.getElementById('srcSel');
const updatedEl = document.getElementById('updated');
const emptyEl = document.getElementById('empty');
const emptyTitle = document.getElementById('emptyTitle');
const emptySub = document.getElementById('emptySub');
const emptyReset = document.getElementById('emptyReset');
const moreWrap = document.getElementById('moreWrap');
const moreBtn = document.getElementById('moreBtn');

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

function currentSection() {
  return SECTIONS.find(s => s.id === activeSection) || SECTIONS[0];
}

function sectionLabel(id) {
  const s = SECTIONS.find(x => x.id === id);
  return s ? s.label : '';
}

/* every item that belongs in the active section + source filter */
function filterList() {
  return ITEMS.filter(i =>
    (!activeSource || i.src === activeSource) && sectionOf(i) === activeSection
  );
}

function renderChips() {
  chipsTrack.innerHTML = '';
  for (const s of SECTIONS) {
    const b = document.createElement('button');
    b.className = 'chip' + (s.id === activeSection ? ' on' : '');
    b.type = 'button';
    b.setAttribute('role', 'tab');
    b.setAttribute('aria-selected', s.id === activeSection ? 'true' : 'false');
    b.textContent = s.label;
    b.onclick = () => {
      if (activeSection === s.id) return;
      activeSection = s.id;
      LIMIT = 150;
      renderChips(); render();
      if (scrollEl) scrollEl.scrollTo({ top: 0, behavior: 'smooth' });
    };
    chipsTrack.appendChild(b);
  }
  const on = chipsTrack.querySelector('.chip.on');
  if (on && on.scrollIntoView) {
    try { on.scrollIntoView({ inline: 'center', block: 'nearest', behavior: 'smooth' }); } catch (e) {}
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

/* the big story on top: newest item whose picture actually loads, else the newest item */
const AR_LETTER = /[\u0621-\u064A]/;

function chooseLead(list, cb) {
  /* Arabic headlines first, newest first inside that */
  const sorted = list.slice().sort((a, b) => {
    const ar = AR_LETTER.test(a.t || '') ? 1 : 0;
    const br = AR_LETTER.test(b.t || '') ? 1 : 0;
    if (ar !== br) return br - ar;
    return new Date(b.ts) - new Date(a.ts);
  });
  const cands = sorted.filter(i => i.img);
  let k = 0, done = false;
  const finish = i => { if (done) return; done = true; cb(i); };
  const next = () => {
    if (k >= cands.length) { finish(sorted[0] || null); return; }
    const c = cands[k++];
    const probe = new Image();
    probe.onload = () => finish(c);
    probe.onerror = () => next();
    probe.src = c.img;
  };
  /* never wait long: the newest item is good enough if no picture answers */
  setTimeout(() => finish(sorted[0] || null), 1200);
  next();
}

function cardEl(i) {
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
  return a;
}

function renderLead(i) {
  if (!i) { leadWrap.hidden = true; return; }
  const sec = currentSection();
  leadLabel.textContent = 'أهم أخبار ' + sec.label;
  leadEl.href = i.l;
  leadEl.innerHTML =
    `<div class="lead-img"><img alt=""></div>` +
    `<div class="lead-body">` +
      `<div class="meta"><span class="src"></span><span class="time"></span></div>` +
      `<h2></h2><p></p><span class="read">اقرأ من المصدر ←</span>` +
    `</div>`;
  const img = leadEl.querySelector('img');
  if (i.img) { img.src = i.img; } else { img.src = 'icon-header.png'; img.classList.add('ph'); }
  img.onerror = () => { img.onerror = null; img.src = 'icon-header.png'; img.classList.add('ph'); };
  leadEl.querySelector('.src').textContent = i.src;
  leadEl.querySelector('.time').textContent = relTime(i.ts);
  leadEl.querySelector('h2').textContent = i.t;
  leadEl.querySelector('p').textContent = i.s;
  leadWrap.hidden = false;
}

function showEmpty(show) {
  emptyEl.hidden = !show;
  if (show) {
    const sec = currentSection();
    emptyTitle.textContent = `لا توجد أخبار في قسم ${sec.label} حالياً`;
    emptySub.textContent = activeSource
      ? 'المصدر المختار ليس فيه أخبار في هذا القسم. جرّب «كل المصادر».'
      : 'نجمع أخبار هذا القسم باستمرار، وسيظهر هنا أول ما يوصل خبر جديد.';
    const other = SECTIONS.filter(x => x.id !== sec.id)
      .map(x => ({ id: x.id, n: ITEMS.filter(i => sectionOf(i) === x.id && (!activeSource || i.src === activeSource)).length }))
      .sort((a, b) => b.n - a.n)[0];
    if (other && other.n) {
      emptyReset.hidden = false;
      emptyReset.textContent = 'شاهد أخبار ' + sectionLabel(other.id);
      emptyReset.dataset.target = other.id;
    } else {
      emptyReset.hidden = !activeSource;
      emptyReset.textContent = 'عرض كل المصادر';
      emptyReset.dataset.target = '';
    }
  }
}

emptyReset.onclick = () => {
  const target = emptyReset.dataset.target;
  if (target) activeSection = target;
  if (!target) { activeSource = ''; srcSel.value = ''; }
  LIMIT = 150;
  renderChips(); render();
};

let renderToken = 0;

function render() {
  /* strictly newest-first: a story that just arrived sits at the top */
  const list = filterList().slice().sort((a, b) => new Date(b.ts || 0) - new Date(a.ts || 0));
  const token = ++renderToken;
  listEl.innerHTML = '';
  showEmpty(list.length === 0);
  if (list.length === 0) {
    leadWrap.hidden = true;
    if (moreWrap) moreWrap.hidden = true;
    return;
  }
  chooseLead(list, lead => {
    if (token !== renderToken) return;
    renderLead(lead);
    const rest = list.filter(i => i !== lead);
    listEl.innerHTML = '';
    for (const i of rest.slice(0, Math.max(0, LIMIT - 1))) listEl.appendChild(cardEl(i));
    if (moreWrap) moreWrap.hidden = !(list.length > LIMIT || archiveIdx < ARCHIVE_DAYS.length);
  });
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
  feedEl.hidden = !news;
  if (!news) { emptyEl.hidden = true; if (moreWrap) moreWrap.hidden = true; }
  matchesEl.hidden = news;
  if (news) render();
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

let lastGen = null;

function applyData(data) {
  ITEMS = data.items || [];
  ARCHIVE_DAYS = data.archive || [];
  lastGen = data.generated;
  const gen = new Date(data.generated);
  updatedEl.textContent = 'آخر تحديث: ' + gen.toLocaleTimeString('ar-EG', { hour: '2-digit', minute: '2-digit' });
}

async function load() {
  try {
    const r = await fetch('data.json?ts=' + Date.now());
    applyData(await r.json());
    renderChips(); renderSources(); render();
  } catch (e) {
    listEl.innerHTML = '<p class="empty">تعذر تحميل الأخبار. تحقق من الاتصال.</p>';
  }
}

/* while the app is open, pick up new items within a minute without disturbing the reader */
setInterval(async () => {
  try {
    const r = await fetch('data.json?ts=' + Date.now());
    const data = await r.json();
    if (data.generated === lastGen) return;
    applyData(data);
    renderSources();
    if (!scrollEl || scrollEl.scrollTop < 240) render();
  } catch (e) {}
}, 60000);

/* archive paging */
if (moreBtn) {
  moreBtn.onclick = async () => {
    moreBtn.disabled = true;
    moreBtn.textContent = 'جاري التحميل…';
    const visible = filterList();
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
  themeBtn.setAttribute('aria-label', t === 'dark' ? 'الوضع النهاري' : 'الوضع الليلي');
  localStorage.setItem('theme', t);
}
themeBtn.onclick = () => applyTheme(document.body.classList.contains('dark') ? 'light' : 'dark');
applyTheme(localStorage.getItem('theme') || (matchMedia('(prefers-color-scheme: dark)').matches ? 'dark' : 'light'));

/* PWA install */
let deferredPrompt = null;
const INSTALL_OFF = 'installDismissed';
const installBar = document.getElementById('installBar');
const installBtn = document.getElementById('installBtn');
const installClose = document.getElementById('installClose');

function hideInstallBar(remember) {
  installBar.hidden = true;
  document.body.classList.remove('has-install-bar');
  if (remember) { try { localStorage.setItem(INSTALL_OFF, '1'); } catch (e) {} }
}

window.addEventListener('beforeinstallprompt', e => {
  e.preventDefault();
  deferredPrompt = e;
  try { if (localStorage.getItem(INSTALL_OFF)) return; } catch (err) {}
  installBar.hidden = false;
  document.body.classList.add('has-install-bar');
});

installClose.onclick = () => hideInstallBar(true);

installBtn.onclick = async () => {
  if (!deferredPrompt) { hideInstallBar(true); return; }
  deferredPrompt.prompt();
  await deferredPrompt.userChoice;
  deferredPrompt = null;
  hideInstallBar(true);
};

window.addEventListener('appinstalled', () => hideInstallBar(true));

if ('serviceWorker' in navigator) {
  navigator.serviceWorker.register('sw.js').catch(() => {});
}

load();
