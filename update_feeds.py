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

# name, url, is_sports_only (False = filter items by sports keywords)
FEEDS = [
    ("قروش الملاعب", "https://egsharks.com/feed", True),
    ("سبورت 360 عربي", "https://arabic.sport360.com/feed", True),
    ("الجزيرة نت - رياضة", "https://www.aljazeera.net/feed", False),
    ("سكاي نيوز عربية - رياضة", "https://www.skynewsarabia.com/rss", False),
    ("الرياضية السعودية", "https://arriyadiyah.com/rss", True),
    ("استاد الدوحة", "https://www.staddoha.com/feed", True),
    ("النهار اللبنانية", "https://www.annahar.com/rss", False),
    ("النهار الجزائرية", "https://www.ennaharonline.com/feed", False),
    ("الشروق الجزائرية", "https://www.echoroukonline.com/feed", False),
    ("المنتخب المغربي", "https://almountakhab.com/feed", True),
    ("هسبريس", "https://www.hespress.com/feed", False),
    ("موزاييك تونس", "https://www.mosaiquefm.net/rss", False),
    ("فيتو", "https://www.vetogate.com/rss", False),
    ("الزمالك الرسمي", "https://el-zamalek.com/feed", True),
    ("بيراميدز الرسمي", "https://pyramidsfc.com/feed", True),
    ("The Guardian", "https://www.theguardian.com/rss", False),
    ("90min", "https://www.90min.com/feed", True),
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
    r'كرة|كورة|مباراة|مباريات|منتخب|الدوري|دوري أبطال|كأس|(?<![\u0621-\u064A])لاعب|(?<![\u0621-\u064A])لاعبين|مدرب|(?<![\u0621-\u064A])هدف|أهداف|هدفين|انتقال|ميركاتو|'
    r'إصابة|تشكيل|بطولة|تصفيات|أولمبي|فيفا|كاف|يويفا|football|soccer|match|league|cup|coach|player|transfer|sport|olympic', re.I)
FOOTBALL_CORE = re.compile(r'كرة|مباراة|منتخب|الدوري|كأس|(?<![\u0621-\u064A])لاعب|مدرب|(?<![\u0621-\u064A])هدف', re.I)
CULTURE = re.compile(r'كتاب|ديوان|رواية|شعر|معرض|ندوة|مهرجان|أمسية|مسرح|فيلم|مؤلف|يوقّع|يوقع|توقيع|سيرة ذاتية', re.I)
# spam and non-sport noise that still slips through the sports word list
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

def fetch(name, url, sports_only):
    out = []
    try:
        req = urllib.request.Request(url, headers=UA)
        with urllib.request.urlopen(req, timeout=20) as r:
            raw = r.read(3_000_000)
        for title, link, desc, dt, img in parse_feed(raw)[:40]:
            if junk(title, desc, sports_only):
                continue
            out.append({
                't': clean(title, 200),
                'l': link,
                's': clean(desc, 180),
                'src': name,
                'ts': norm_time(dt),
                'img': img,
            })
        print(f"OK   {name}: {len(out)}", file=sys.stderr)
    except Exception as ex:
        print(f"FAIL {name}: {ex}", file=sys.stderr)
    return out

def main():
    items = []
    with concurrent.futures.ThreadPoolExecutor(max_workers=8) as pool:
        for res in pool.map(lambda f: fetch(*f), FEEDS):
            items.extend(res)
    items.sort(key=lambda x: x['ts'] or '', reverse=True)
    items = items[:400]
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
    print(f"wrote {keep} latest items -> data.json; archive days: {len(days)} (+{archived} new)", file=sys.stderr)
    print(f'RESULT=updated {len(fresh)}')

if __name__ == '__main__':
    main()
