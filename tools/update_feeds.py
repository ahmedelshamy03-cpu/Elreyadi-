#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
update_feeds.py - pulls headlines + short snippets from confirmed RSS feeds
and writes ../data.json for the El Reyadi prototype.

Run manually:  python3 tools/update_feeds.py
Or automatically via the GitHub Action in .github/workflows/update.yml
"""
import json, re, html, sys, urllib.request, concurrent.futures
from datetime import datetime, timezone
from email.utils import parsedate_to_datetime
import xml.etree.ElementTree as ET

UA = {'User-Agent': 'Mozilla/5.0 (compatible; ElReyadiBot/0.1; +https://example.com)'}

# name, url, sports_only (False = filter items by sports keywords), section region
FEEDS = [
    # ---- مصر
    ("أهلي أونلاين", "https://ahly.online/feed", True, "egypt"),
    ("كرة 180", "https://kora180.com/feed", True, "egypt"),
    ("كون 24", "https://koon24.com/feed", True, "egypt"),
    ("اليوم السابع رياضة", "https://www.youm7.com/rss/SectionRss?SectionID=298", True, "egypt"),
    ("فيتو", "https://www.vetogate.com/rss", False, "egypt"),
    ("الزمالك الرسمي", "https://el-zamalek.com/feed", True, "egypt"),
    ("بيراميدز الرسمي", "https://pyramidsfc.com/feed", True, "egypt"),
    ("قروش الملاعب", "https://egsharks.com/feed", True, "egypt"),
    ("المصري اليوم", "https://www.almasryalyoum.com/rss/rssfeed?sectionId=0", False, "egypt"),
    ("ثروة", "https://tharwa.news/feed", False, "egypt"),
    # ---- عرب
    ("الرياضية السعودية", "https://arriyadiyah.com/rss", True, "arab"),
    ("سبورت 360 عربي", "https://arabic.sport360.com/feed", True, "arab"),
    ("استاد الدوحة", "https://www.staddoha.com/feed", True, "arab"),
    ("الجزيرة نت - رياضة", "https://www.aljazeera.net/feed", False, "arab"),
    ("سكاي نيوز عربية - رياضة", "https://www.skynewsarabia.com/rss", False, "arab"),
    ("النهار اللبنانية", "https://www.annahar.com/rss", False, "arab"),
    ("العربي الجديد", "https://www.alaraby.co.uk/rss", False, "arab"),
    ("الشرق الأوسط", "https://aawsat.com/feed", False, "arab"),
    # ---- إفريقيا
    ("المنتخب المغربي", "https://almountakhab.com/feed", True, "africa"),
    ("هسبريس", "https://www.hespress.com/feed", False, "africa"),
    ("موزاييك تونس", "https://www.mosaiquefm.net/rss", False, "africa"),
    ("النهار الجزائرية", "https://www.ennaharonline.com/feed", False, "africa"),
    ("الشروق الجزائرية", "https://www.echoroukonline.com/feed", False, "africa"),
    ("DZfoot", "https://www.dzfoot.com/feed", True, "africa"),
    ("Africa Top Sports", "https://www.africatopsports.com/feed", True, "africa"),
    ("Ghana Soccer Net", "https://ghanasoccernet.com/feed", True, "africa"),
    ("Complete Sports", "https://www.completesports.com/feed", True, "africa"),
    ("Kick Off", "https://www.kickoff.com/rss", True, "africa"),
    ("BBC Sport Africa", "https://feeds.bbci.co.uk/sport/africa/rss.xml", True, "africa"),
    ("Soccer Laduma", "https://www.soccerladuma.co.za/rss", True, "africa"),
    # ---- عالم
    ("The Guardian Football", "https://www.theguardian.com/football/rss", True, "world"),
    ("90min", "https://www.90min.com/feed", True, "world"),
    ("BBC Sport", "https://feeds.bbci.co.uk/sport/rss.xml", True, "world"),
    ("Sky Sports", "https://www.skysports.com/rss/11095", True, "world"),
    ("ESPN Soccer", "https://www.espn.com/espn/rss/soccer/news", True, "world"),
    ("talkSPORT", "https://talksport.com/feed", True, "world"),
    ("Football Italia", "https://www.football-italia.net/feed", True, "world"),
]

SPORT_KW = re.compile(
    "كرة|كورة|كوره|الأهلي|الاهلي|الزمالك|بيراميدز|مباراة|مباراه|دوري|الدوري|هدف|أهداف|لاعب|منتخب|"
    "كأس|بطولة|سبورت|رياضة|رياضي|ملعب|مدرب|حارس|تشكيل|انتقال|ميركاتو|حكم|نادي|النادي|تدريب|إصابة|"
    "football|soccer|match|league|goal|cup|club|coach|player|transfer|sport", re.I)

ENTERTAIN = re.compile(r'مسلسل|سينما|دراما|مهرجان|فنان|فنانة|أغنية|فيلم|movie|series|actor|actress', re.I)
CRIME = re.compile(r'إعدام|محاكمة|محكمة|قتل|قتيل|جريمة|جناية|حبس|مخدرات|سرقة|القبض على|ضبطية|اغتيال|انتحار|تعذيب|تحرش', re.I)
TITLE_SPORT = re.compile(
    r'كرة|كورة|مباراة|مباريات|منتخب|الدوري|دوري أبطال|كأس|ملعب|لاعب|لاعبين|مدرب|هدف|أهداف|هدفين|انتقال|ميركاتو|'
    r'إصابة|تشكيل|بطولة|تصفيات|أولمبي|فيفا|كاف|يويفا|رياضي|رياضة|بطل|نهائي|'
    r'football|soccer|match|league|cup|coach|player|transfer|sport|olympic', re.I)
POLITICS = re.compile(
    r'حكومة|وزير|رئيس الوزراء|مجلس النواب|حزب|إيران|إيراني|انتخابات|حرب|غزة|سوريا|دمشق|البيت الأبيض|'
    r'ترامب|بوتين|الاحتلال|مفاوضات|دبلوماسي|الخارجية|قضاء|المجلس العدلي|النيابة|عقوبات|اقتصاد|الدولار|'
    r'التضخم|الذكاء الاصطناعي|صحة|طقس|هجرة|شيعي|سنّي|سني|الحرس الثوري|حزب الله|الرئاسة|برلمان', re.I)
GEN_SPORT = re.compile(
    r'(?<![\u0621-\u064A])كرة|كورة|مباراة|مباريات|منتخب|الدوري|دوري أبطال|كأس|(?<![\u0621-\u064A])لاعب|(?<![\u0621-\u064A])لاعبين|مدرب|(?<![\u0621-\u064A])هدف|أهداف|هدفين|انتقال|ميركاتو|'
    r'إصابة|تشكيل|بطولة|تصفيات|أولمبي|فيفا|كاف|يويفا|football|soccer|match|league|cup|coach|player|transfer|sport|olympic', re.I)
FOOTBALL_CORE = re.compile(r'كرة|مباراة|منتخب|الدوري|كأس|(?<![\u0621-\u064A])لاعب|مدرب|(?<![\u0621-\u064A])هدف', re.I)
CULTURE = re.compile(r'كتاب|ديوان|رواية|شعر|معرض|ندوة|مهرجان|أمسية|مسرح|فيلم|مؤلف|يوقّع|يوقع|توقيع|سيرة ذاتية', re.I)
# spam and non-sport noise that still slips through the sports word list
MAX_AGE_DAYS = 14

def too_old(ts):
    try:
        d = datetime.fromisoformat(ts)
    except Exception:
        return False
    if d.tzinfo is None:
        d = d.replace(tzinfo=timezone.utc)
    age = (datetime.now(timezone.utc) - d).days
    return age > MAX_AGE_DAYS or age < -1

SPAM = re.compile(
    r'[\u0E00-\u0E7F]|ufabet|ufa\d|สล็อต|คาสิโน|ทางเข้า|แทงบอล|บาคาร่า|pgslot|pg168|kingkong|casino|slot online|'
    r'(?<![\u0621-\u064A])(?:فلل|لياسة|دهان|ديكور|تشطيب|مقاولات|عقارات|رخام|واجهات)', re.I)
NONSPORT_EVENT = re.compile(
    r'تسرب|حريق|انفجار|حادث سير|حادث مروري|ضحايا|وفيات|أمطار|سيول|زلزال|انقطاع الكهرباء|مياه الشرب', re.I)

def junk(title, desc, sports_only):
    """True when an item should not reach the feed."""
    t = title or ''
    both = t + ' ' + (desc or '')
    if SPAM.search(both):
        return True
    if NONSPORT_EVENT.search(t) and not FOOTBALL_CORE.search(both):
        return True
    if not sports_only:
        if not GEN_SPORT.search(t):
            return True
        if (POLITICS.search(t) or CULTURE.search(t)) and not FOOTBALL_CORE.search(t):
            return True
    if ENTERTAIN.search(both) and not STRONG.search(both):
        return True
    if CRIME.search(clean(title) + ' ' + clean(desc)) and 'المحكمة الرياضية' not in both:
        return True
    return False

STRONGEST = re.compile(r'كرة|كورة|مباراة|ماتش|هدف|أهداف|دوري|لاعب|حارس مرمى|football|soccer|match|goal|league', re.I)
STRONG = re.compile(r'كرة|كورة|كوره|ماتش|مباراة|مباراه|هدف|أهداف|دوري|الدوري|لاعب|نادي|النادي|منتخب|ملعب|مدرب|حارس|كأس|football|soccer|match|goal|league|club|player|coach|cup', re.I)

def clean(t, n=200):
    t = re.sub(r'<[^>]+>', ' ', t or '')
    t = html.unescape(t)
    t = re.sub(r'\s+', ' ', t).strip()
    return (t[:n].rstrip() + '…') if len(t) > n else t

def parse_feed(raw):
    items = []
    root = ET.fromstring(raw)
    ns = {'a': 'http://www.w3.org/2005/Atom'}
    for it in root.iter('item'):
        def g(tag):
            el = it.find(tag)
            return (el.text or '') if el is not None else ''
        title, link = g('title').strip(), g('link').strip()
        desc = g('description') or g('summary')
        dt = g('pubDate') or g('date')
        img = item_image(it, desc)
        if title and link:
            items.append((title, link, desc, dt, img))
    if not items:  # Atom
        for e in root.iter('{http://www.w3.org/2005/Atom}entry'):
            def g(tag):
                el = e.find('a:' + tag, ns)
                return (el.text or '') if el is not None else ''
            title = g('title').strip()
            link_el = e.find('a:link', ns)
            link = link_el.get('href', '') if link_el is not None else ''
            desc = g('summary') or g('content')
            dt = g('updated') or g('published')
            img = item_image(e, desc)
            if title and link:
                items.append((title, link, desc, dt, img))
    return items

def parse_items_regex(raw):
    """Fallback for feeds whose XML is broken (stray </br>, extra roots)."""
    txt = raw.decode('utf-8', 'ignore') if isinstance(raw, bytes) else raw
    txt = txt.replace('</br>', '<br/>')
    out = []
    for block in re.findall(r'<item[^>]*>(.*?)</item>', txt, re.S):
        def g(tag):
            m = re.search(r'<%s[^>]*>(.*?)</%s>' % (tag, tag), block, re.S)
            if not m:
                return ''
            v = m.group(1).strip()
            v = re.sub(r'^<!\[CDATA\[|\]\]>$', '', v)
            return v.strip()
        title, link = g('title'), g('link')
        desc = g('description') or g('summary')
        dt = g('pubDate') or g('date')
        img = ''
        m = re.search(r'<img[^>]+src=["\'](http[^"\']+)["\']', desc or '', re.I)
        if m:
            img = m.group(1)
        if title and link:
            out.append((title, link, desc, dt, img))
    return out

MRSS = '{http://search.yahoo.com/mrss/}'
def item_image(it, desc):
    for tag in (MRSS + 'content', MRSS + 'thumbnail'):
        for el in it.iter(tag):
            u = el.get('url', '')
            if u.startswith('http'):
                return u
    for el in it.iter('enclosure'):
        if (el.get('type') or '').startswith('image') and el.get('url', '').startswith('http'):
            return el.get('url')
    m = re.search(r'<img[^>]+src=["\'](http[^"\']+)["\']', desc or '', re.I)
    return m.group(1) if m else ''

OG_RE = re.compile(r'<meta[^>]+(?:property|name)=["\']og:image["\'][^>]+content=["\'](http[^"\']+)["\']', re.I)
OG_RE2 = re.compile(r'<meta[^>]+content=["\'](http[^"\']+)["\'][^>]+(?:property|name)=["\']og:image["\']', re.I)

def fill_og_image(item):
    try:
        req = urllib.request.Request(item['l'], headers=UA)
        with urllib.request.urlopen(req, timeout=8) as r:
            raw = r.read(800_000).decode('utf-8', 'ignore')
        m = OG_RE.search(raw) or OG_RE2.search(raw)
        if m:
            item['img'] = m.group(1)
    except Exception:
        pass

def norm_time(dt):
    if not dt:
        return ''
    try:
        d = parsedate_to_datetime(dt)
    except Exception:
        try:
            d = datetime.fromisoformat(dt.replace('Z', '+00:00'))
        except Exception:
            return ''
    if d.tzinfo is None:
        d = d.replace(tzinfo=timezone.utc)
    return d.astimezone(timezone.utc).isoformat()

def fetch(name, url, sports_only, region='world'):
    out = []
    try:
        req = urllib.request.Request(url, headers=UA)
        with urllib.request.urlopen(req, timeout=20) as r:
            raw = r.read(3_000_000)
        try:
            parsed = parse_feed(raw)
        except ET.ParseError:
            parsed = parse_items_regex(raw)
        for title, link, desc, dt, img in parsed[:40]:
            if junk(title, desc, sports_only):
                continue
            ts = norm_time(dt) or datetime.now(timezone.utc).isoformat()
            if too_old(ts):
                continue
            out.append({
                't': clean(title, 200),
                'l': link,
                's': re.sub(r'\s*المصدر\s*:.*$', '', clean(desc, 180)).strip(),
                'src': name,
                'reg': region,
                'ts': ts,
                'img': img,
            })
        print(f"OK   {name}: {len(out)}", file=sys.stderr)
    except Exception as ex:
        print(f"FAIL {name}: {ex}", file=sys.stderr)
    return out


# ---------------------------------------------------------------- links
# Some outlets hand out an app-install interstitial (Firebase dynamic links,
# filgoal.page.link) instead of the article. Unwrap those and strip tracking
# parameters so a tap in the app always lands on the publisher's own page.
from urllib.parse import urlsplit, urlunsplit, parse_qs, urlencode

DYN_HOSTS = ('page.link', 'goo.gl', 'bit.ly', 't.co', 'tinyurl.com', 'lnk.to')
TRACK_PARAM = re.compile(r'^(utm_|fbclid$|gclid$|mc_|_ga$|yclid$|igshid$|spm$|ref$|ref_|source$|campaign$)', re.I)


def unwrap_link(url, depth=0):
    """Follow a dynamic/app link to the publisher URL. Returns the input when unsure."""
    if not url or depth > 3:
        return url
    host = (urlsplit(url).hostname or '').lower()
    if not any(host.endswith(h) for h in DYN_HOSTS):
        return url
    q = parse_qs(urlsplit(url).query)
    for key in ('link', 'url', 'target', 'deep_link_value', 'af_dp'):
        vals = q.get(key) or []
        if vals and vals[0].startswith('http'):
            return unwrap_link(vals[0], depth + 1)
    try:
        req = urllib.request.Request(url, headers=UA, method='GET')
        with urllib.request.urlopen(req, timeout=8) as r:
            final = r.geturl()
        if final and final != url:
            return unwrap_link(final, depth + 1)
    except Exception:
        pass
    return url


def clean_link(url):
    """Unwrap app links, drop tracking parameters and the fragment."""
    if not url:
        return url
    u = unwrap_link(url)
    try:
        parts = urlsplit(u)
        if not parts.scheme:
            return u
        pairs = [(k, v) for k, vs in parse_qs(parts.query, keep_blank_values=True).items()
                 if not TRACK_PARAM.match(k) for v in vs]
        query = urlencode(pairs)
        scheme = parts.scheme
        if scheme == 'http':
            # dynamic links often hand back http; keep the reader on https when it works
            probe_url = 'https://%s%s' % (parts.netloc, urllib.parse.quote(parts.path or '/', safe="/%:@&=+$,;~()'!*"))
            try:
                probe = urllib.request.Request(probe_url, headers=UA)
                with urllib.request.urlopen(probe, timeout=6) as r:
                    if r.status < 400:
                        scheme = 'https'
            except urllib.error.HTTPError as he:
                # a 403/404 still proves the host answers on https
                if he.code < 500:
                    scheme = 'https'
            except Exception:
                pass
        # keep the stored link ASCII so any client (and any server) accepts it
        path = urllib.parse.quote(parts.path, safe="/%:@&=+$,;~()'!*")
        return urlunsplit((scheme, parts.netloc, path, query, ''))
    except Exception:
        return u

def main():
    import os
    items = []
    with concurrent.futures.ThreadPoolExecutor(max_workers=12) as pool:
        for res in pool.map(lambda f: fetch(*f), FEEDS):
            items.extend(res)
    # Outlets with no RSS: HTML adapters live in scrape.py, run only with SCRAPE=1,
    # and stay fully guarded so a broken page can never break the RSS refresh.
    scrape_names = []
    try:
        sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
        import scrape
        if scrape.enabled():
            extra = scrape.fetch_all()
            scrape_names = list(scrape.ADAPTERS)
            print('scrape added %d items' % len(extra), file=sys.stderr)
            items.extend(extra)
    except Exception as ex:
        print('scrape skipped: %s' % ex, file=sys.stderr)

    # ---- health: a source that returns nothing is loud, never silent
    from collections import Counter
    counts = Counter(i['src'] for i in items)
    names = [f[0] for f in FEEDS] + scrape_names
    zero = [n for n in names if counts.get(n, 0) == 0]
    secs = Counter(i.get('reg') or '?' for i in items)
    health = {
        'at': datetime.now(timezone.utc).isoformat(),
        'sources': len(names),
        'items': len(items),
        'sections': dict(secs),
        'zero': zero,
        'by_source': {n: counts.get(n, 0) for n in names},
    }
    print('HEALTH sources=%d items=%d sections=%s' % (len(names), len(items), dict(secs)), file=sys.stderr)
    for n in zero:
        print('ALERT zero items: %s' % n, file=sys.stderr)
    for sec, c in secs.items():
        if c == 0:
            print('ALERT section empty: %s' % sec, file=sys.stderr)

    # every adapter goes through the same link cleanup
    for it in items:
        it['l'] = clean_link(it.get('l') or '')

    items.sort(key=lambda x: x['ts'] or '', reverse=True)
    items = items[:1500]
    missing = [i for i in items if not i.get('img')]
    with concurrent.futures.ThreadPoolExecutor(max_workers=12) as pool:
        list(pool.map(fill_og_image, missing))
    import os
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    from update_archive import split, load_items, load_archive, _key
    base = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
    known = {_key(i) for i in load_items(os.path.join(base, 'data.json'))}
    known |= {_key(i) for i in load_archive(os.path.join(base, 'archive'))}
    fresh = [i for i in items if _key(i) not in known]
    if not fresh:
        print('nothing new since the last build', file=sys.stderr)
        print('RESULT=nochange')
        return
    keep, days, archived = split(items, base)
    try:
        hp = os.path.join(base, 'data.json')
        with open(hp, encoding='utf-8') as fh:
            d = json.load(fh)
        d['health'] = health
        with open(hp, 'w', encoding='utf-8') as fh:
            json.dump(d, fh, ensure_ascii=False, separators=(',', ':'))
    except Exception as ex:
        print('health not written: %s' % ex, file=sys.stderr)
    print(f"wrote {keep} latest items -> data.json; archive days: {len(days)} (+{archived} new)", file=sys.stderr)
    print(f'RESULT=updated {len(fresh)}')

if __name__ == '__main__':
    main()
