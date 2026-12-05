#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
scrape.py - HTML adapters for Egyptian sports outlets that publish no RSS.

Deliberately isolated from the RSS path in update_feeds.py:
  * nothing here runs unless SCRAPE=1 is set in the environment,
  * every adapter is wrapped so a broken page, a timeout or a layout change
    returns an empty list instead of raising,
  * update_feeds.py calls fetch_all() inside its own try/except as well.

Test without touching the live build:
    python3 tools/scrape.py --test
"""
import os
import re
import sys
import html
import json
import urllib.request
import urllib.error
import concurrent.futures
import urllib.parse
from datetime import datetime, timezone, timedelta

BROWSER_UA = ('Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) '
              'AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0 Safari/537.36')
HEADERS = {
    'User-Agent': BROWSER_UA,
    'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
    'Accept-Language': 'ar,en;q=0.9',
}
CAIRO = timezone(timedelta(hours=2))
PER_SOURCE = 25

AR_MONTHS = {
    'يناير': 1, 'فبراير': 2, 'مارس': 3, 'أبريل': 4, 'ابريل': 4, 'مايو': 5, 'يونيو': 6,
    'يوليو': 7, 'أغسطس': 8, 'اغسطس': 8, 'سبتمبر': 9, 'أكتوبر': 10, 'اكتوبر': 10,
    'نوفمبر': 11, 'ديسمبر': 12,
}
# clubs and competitions: the general-news sites write a sports story without
# ever using the word رياضة, so the RSS keyword list alone is not enough here
CLUBS = re.compile(
    r'الأهلي|الاهلي|الزمالك|بيراميدز|الإسماعيلي|الاسماعيلي|سموحة|إنبي|انبي|الاتحاد السكندري|'
    r'سيراميكا|فاركو|الجونة|بتروجت|المقاولون|حرس الحدود|وادي دجلة|المصري البورسعيدي|النادي المصري|'
    r'رونالدو|ميسي|صلاح|مرموش|أوسوريو|كولر|جوزيه|حسام حسن|'
    r'دوري أبطال|الكونفدرالية|السوبر|المونديال|كأس العالم|المنتخب|الفراعنة|'
    r'football|soccer|FIFA|CAF|UEFA|Premier League|Champions League', re.I)

AR_DATE = re.compile(r'(\d{1,2})\s+([\u0621-\u064A]{3,10})\s+(\d{4})')
LD_DATE = re.compile(r'"datePublished"\s*:\s*[\'"]([^\'"]+)[\'"]')


def _safe(url):
    """Arabic paths are fine in a browser, but urllib needs them percent-encoded."""
    parts = urllib.parse.urlsplit(url)
    path = urllib.parse.quote(parts.path, safe="/%:@&=+$,;~()'!*")
    query = urllib.parse.quote(parts.query, safe="=&%:@+,;/?:'")
    return urllib.parse.urlunsplit((parts.scheme, parts.netloc, path, query, ''))


def get(url, timeout=20):
    req = urllib.request.Request(_safe(url), headers=HEADERS)
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read(4_000_000).decode('utf-8', 'ignore')


def _text(fragment):
    t = re.sub(r'<[^>]+>', ' ', fragment or '')
    t = html.unescape(t)
    return re.sub(r'\s+', ' ', t).strip()


def _is_sport(title, sports_only):
    """Sports gate for scraped pages. RSS feeds keep their own rules."""
    import update_feeds as uf
    t = title or ''
    if uf.SPAM.search(t):
        return False
    if uf.NONSPORT_EVENT.search(t) and not uf.FOOTBALL_CORE.search(t):
        return False
    if uf.ENTERTAIN.search(t) and not uf.STRONG.search(t):
        return False
    if uf.CRIME.search(t) and 'المحكمة الرياضية' not in t:
        return False
    if sports_only:
        return True
    return bool(uf.GEN_SPORT.search(t) or CLUBS.search(t))


def _today_cairo():
    return datetime.now(CAIRO).date()


def _day_ts(day, index):
    """A date-only card: keep the day, and for today keep page order newest-first."""
    if day == _today_cairo():
        return (datetime.now(timezone.utc) - timedelta(minutes=3 * index)).isoformat()
    return datetime(day.year, day.month, day.day, tzinfo=timezone.utc).isoformat()


def _ld_time(page):
    m = LD_DATE.search(page or '')
    if not m:
        return ''
    raw = m.group(1).strip()
    try:
        d = datetime.fromisoformat(raw.replace('Z', '+00:00'))
    except Exception:
        return ''
    if d.tzinfo is None:
        d = d.replace(tzinfo=CAIRO)
    return d.astimezone(timezone.utc).isoformat()


# ---------------------------------------------------------------- adapters
# Each adapter returns [(title, url, ts, img), ...] in page order.

def parse_yallakora(page):
    out, seen = [], set()
    for m in re.finditer(r'<a[^>]+href="(/[^"]*?/news/\d+/[^"]*)"[^>]*>(.*?)</a>', page, re.S):
        url = 'https://www.yallakora.com' + m.group(1)
        title = _text(m.group(2))
        dm = AR_DATE.search(title)
        day = None
        if dm and dm.group(2) in AR_MONTHS:
            try:
                day = datetime(int(dm.group(3)), AR_MONTHS[dm.group(2)], int(dm.group(1))).date()
            except Exception:
                day = None
            title = AR_DATE.sub('', title).strip()
        if not title or len(title) < 15:
            continue
        key = url.split('#')[0]
        if key in seen:
            continue
        seen.add(key)
        ts = _day_ts(day, len(out)) if day else ''
        out.append((title, key, ts, ''))
    return out


def parse_filgoal(page):
    out, seen = [], set()
    for m in re.finditer(r'<a[^>]+href="([^"]*/articles/\d+/[^"]*)"[^>]*>(.*?)</a>', page, re.S):
        href = html.unescape(m.group(1))
        url = href if href.startswith('http') else 'https://www.filgoal.com' + href
        blk = m.group(2)
        hm = re.search(r'<h2[^>]*>(.*?)</h2>', blk, re.S)
        title = _text(hm.group(1)) if hm else _text(blk)
        if not title or len(title) < 15:
            continue
        key = url.split('#')[0]
        if key in seen:
            continue
        seen.add(key)
        img = ''
        im = re.search(r'<img[^>]+src="([^"]+)"', m.group(2), re.I)
        if im:
            img = im.group(1)
            if img.startswith('//'):
                img = 'https:' + img
        out.append((title, key, '', img))
    return out


def parse_shorouk(page):
    out, seen = [], set()
    for m in re.finditer(r'<a[^>]+href="([^"]*/news/view\.aspx\?cdate=\d+&(?:amp;)?id=[^"]*)"[^>]*>(.*?)</a>', page, re.S):
        href = html.unescape(m.group(1))
        url = href if href.startswith('http') else 'https://www.shorouknews.com' + href
        title = _text(m.group(2))
        if not title or len(title) < 15:
            continue
        key = url.split('#')[0]
        if key in seen:
            continue
        seen.add(key)
        day = None
        cm = re.search(r'cdate=(\d{2})(\d{2})(\d{4})', key)
        if cm:
            try:
                day = datetime(int(cm.group(3)), int(cm.group(2)), int(cm.group(1))).date()
            except Exception:
                day = None
        ts = _day_ts(day, len(out)) if day else ''
        out.append((title, key, ts, ''))
    return out


# name -> (list pages to read, parser, region, sports_only, fill time from article page)
ADAPTERS = {
    'يلا كورة': (['https://www.yallakora.com/'], parse_yallakora, 'egypt', True, False),
    'في الجول': (['https://www.filgoal.com/'], parse_filgoal, 'egypt', True, True),
    'الشروق رياضة': (['https://www.shorouknews.com/sports/'], parse_shorouk, 'egypt', False, True),
}


def _one(name, spec):
    pages, parser, region, sports_only, need_time = spec
    import update_feeds as uf          # lazy: avoids a circular import
    rows = []
    for page_url in pages:
        try:
            rows.extend(parser(get(page_url)))
        except Exception as ex:
            print('SCRAPE-FAIL %s %s: %s' % (name, page_url, ex), file=sys.stderr)
    items, seen = [], set()
    for title, url, ts, img in rows:
        if url in seen:
            continue
        seen.add(url)
        if not _is_sport(title, sports_only):
            continue
        items.append({'t': uf.clean(title, 200), 'l': url, 's': '', 'src': name,
                      'reg': region, 'ts': ts, 'img': img, '_need_time': need_time and not ts})
    items = items[:PER_SOURCE]
    todo = [i for i in items if i['_need_time']]
    if todo:
        def fill(it):
            try:
                it['ts'] = _ld_time(get(it['l'], timeout=10))
            except Exception:
                it['ts'] = ''
        with concurrent.futures.ThreadPoolExecutor(max_workers=6) as pool:
            list(pool.map(fill, todo))
    now = datetime.now(timezone.utc).isoformat()
    for it in items:
        it.pop('_need_time', None)
        if not it['ts']:
            it['ts'] = now
        if uf.too_old(it['ts']):
            it['ts'] = now
    print('SCRAPE OK   %s: %d' % (name, len(items)), file=sys.stderr)
    return items


def fetch_all():
    """Every adapter runs guarded: one bad layout never touches the others."""
    out = []
    names = list(ADAPTERS)
    with concurrent.futures.ThreadPoolExecutor(max_workers=3) as pool:
        futures = {pool.submit(_one, n, ADAPTERS[n]): n for n in names}
        for f in concurrent.futures.as_completed(futures):
            name = futures[f]
            try:
                out.extend(f.result())
            except Exception as ex:
                print('SCRAPE-FAIL %s: %s' % (name, ex), file=sys.stderr)
    return out


def enabled():
    return os.environ.get('SCRAPE', '0') == '1'


def _test():
    for name, spec in ADAPTERS.items():
        try:
            items = _one(name, spec)
        except Exception as ex:
            print('FAILED  %s: %s' % (name, ex))
            continue
        print('\n== %s: %d items' % (name, len(items)))
        for it in items[:5]:
            print('   %s | %s' % (it['ts'][:16], it['t'][:80]))
            print('   %s' % it['l'][:110])


if __name__ == '__main__':
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    _test()
