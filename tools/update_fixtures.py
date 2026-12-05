#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
update_fixtures.py - pulls today's fixtures/results from ESPN's public
scoreboard JSON and writes ../fixtures.json for the El Reyadi prototype.

Source note: ESPN site API (no key). Prototype-grade only - switch to a
licensed API (e.g. API-Football) for production.

Run manually:  python3 tools/update_fixtures.py
"""
import json, sys, urllib.request, concurrent.futures
from datetime import datetime, timezone

UA = {'User-Agent': 'Mozilla/5.0 (iPhone; CPU iPhone OS 17_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.0 Mobile/15E148 Safari/604.1', 'Accept': 'application/json'}
BASE = 'https://site.api.espn.com/apis/site/v2/sports/soccer/{}/scoreboard'

# slug -> Arabic competition name
LEAGUES = [
    ('fifa.worldq.caf', 'تصفيات كأس العالم - أفريقيا'),
    ('fifa.friendly', 'مباريات ودية - منتخبات'),
    ('fifa.world', 'كأس العالم'),
    ('uefa.champions', 'دوري أبطال أوروبا'),
    ('uefa.europa', 'الدوري الأوروبي'),
    ('eng.1', 'الدوري الإنجليزي'),
    ('esp.1', 'الدوري الإسباني'),
    ('ita.1', 'الدوري الإيطالي'),
    ('ger.1', 'الدوري الألماني'),
    ('fra.1', 'الدوري الفرنسي'),
]

# common club/team names -> Arabic (fallback: ESPN display name)
AR = {
    'Al Ahly': 'الأهلي', 'Zamalek': 'الزمالك', 'Pyramids': 'بيراميدز',
    'Egypt': 'منتخب مصر', 'Real Madrid': 'ريال مدريد', 'Barcelona': 'برشلونة',
    'Atletico Madrid': 'أتلتيكو مدريد', 'Liverpool': 'ليفربول',
    'Manchester City': 'مانشستر سيتي', 'Manchester United': 'مانشستر يونايتد',
    'Arsenal': 'أرسنال', 'Chelsea': 'تشيلسي', 'Tottenham': 'توتنهام',
    'Bayern Munich': 'بايرن ميونخ', 'Borussia Dortmund': 'بوروسيا دورتموند',
    'Paris Saint-Germain': 'باريس سان جيرمان', 'Inter': 'إنتر ميلان',
    'AC Milan': 'ميلان', 'Juventus': 'يوفنتوس', 'Napoli': 'نابولي',
    'Morocco': 'المغرب', 'Algeria': 'الجزائر', 'Tunisia': 'تونس',
    'Saudi Arabia': 'السعودية', 'Senegal': 'السنغال', 'Nigeria': 'نيجيريا',
    'Cameroon': 'الكاميرون', 'Ghana': 'غانا', 'Ivory Coast': 'ساحل العاج',
    'South Africa': 'جنوب أفريقيا', 'Mali': 'مالي', 'Burkina Faso': 'بوركينا فاسو',
    'Congo DR': 'الكونغو الديمقراطية', 'Panama': 'بنما', 'Peru': 'بيرو',
    'Spain': 'إسبانيا', 'Argentina': 'الأرجنتين', 'France': 'فرنسا',
    'England': 'إنجلترا', 'Germany': 'ألمانيا', 'Italy': 'إيطاليا',
    'Portugal': 'البرتغال', 'Netherlands': 'هولندا', 'Brazil': 'البرازيل',
    'Uruguay': 'أوروغواي', 'Colombia': 'كولومبيا', 'USA': 'أمريكا', 'Mexico': 'المكسيك',
    'AS Roma': 'روما', 'Roma': 'روما', 'Lazio': 'لاتسيو', 'Atalanta': 'أتالانتا',
    'Villarreal': 'فياريال', 'Sevilla': 'إشبيلية', 'Valencia': 'فالنسيا',
    'Real Sociedad': 'ريال سوسيداد', 'Athletic Club': 'أتلتيك بلباو',
    'Galatasaray': 'غلطة سراي', 'Fenerbahce': 'فنربخشة', 'Ajax': 'أياكس',
    'PSV Eindhoven': 'آيندهوفن', 'Feyenoord Rotterdam': 'فينورد', 'Feyenoord': 'فينورد',
    'Sporting CP': 'سبورتينغ', 'Porto': 'بورتو', 'Benfica': 'بنفيكا',
    'Aston Villa': 'أستون فيلا', 'Newcastle United': 'نيوكاسل', 'West Ham United': 'وست هام',
    'Brighton & Hove Albion': 'برايتون', 'Everton': 'إيفرتون', 'Leeds United': 'ليدز يونايتد',
    'RB Leipzig': 'لايبزيغ', 'Bayer 04 Leverkusen': 'باير ليفركوزن',
    'Olympique Marseille': 'مارسيليا', 'AS Monaco': 'موناكو', 'Lille': 'ليل', 'Lyon': 'ليون',
    'AEK Athens': 'أيك أثينا', 'Olympiacos': 'أولمبياكوس', 'Celtic': 'سيلتيك',
    'Al Ittihad': 'الاتحاد', 'Al Hilal': 'الهلال', 'Al Nassr': 'النصر',
    'Simba SC': 'سيمبا', 'Mamelodi Sundowns': 'صن داونز', 'Esperance': 'الترجي',
    'Wydad AC': 'الوداد', 'Raja Casablanca': 'الرجاء', 'TP Mazembe': 'مازيمبي',
    'DR Congo': 'الكونغو الديمقراطية', 'Cape Verde': 'الرأس الأخضر',
}

def fetch_league(slug):
    try:
        req = urllib.request.Request(BASE.format(slug), headers=UA)
        with urllib.request.urlopen(req, timeout=15) as r:
            return json.loads(r.read().decode('utf-8'))
    except Exception as ex:
        print(f"FAIL {slug}: {ex}", file=sys.stderr)
        return {}

def ar_name(team):
    name = team.get('displayName', '')
    return AR.get(name) or AR.get(team.get('shortDisplayName', ''), '') or name

def parse(slug, data):
    matches = []
    for ev in data.get('events', []):
        comp = (ev.get('competitions') or [{}])[0]
        status = (ev.get('status') or {}).get('type') or {}
        state = status.get('state', 'pre')  # pre | in | post
        m = {
            'time': ev.get('date', ''),
            'state': state,
            'detail': status.get('shortDetail', ''),
        }
        for c in comp.get('competitors', []):
            side = 'home' if c.get('homeAway') == 'home' else 'away'
            m[side] = ar_name(c.get('team') or {})
            sc = c.get('score')
            try:
                m[side + 'Score'] = int(sc)
            except (TypeError, ValueError):
                m[side + 'Score'] = None
        if 'home' in m and 'away' in m:
            matches.append(m)
    return matches

def main():
    comps = []
    with concurrent.futures.ThreadPoolExecutor(max_workers=6) as pool:
        results = dict(zip([s for s, _ in LEAGUES],
                           pool.map(lambda s: fetch_league(s), [s for s, _ in LEAGUES])))
    for slug, name_ar in LEAGUES:
        matches = parse(slug, results.get(slug) or {})
        if matches:
            comps.append({'id': slug, 'name': name_ar, 'matches': matches})
            print(f"OK   {slug}: {len(matches)}", file=sys.stderr)
    out = {'generated': datetime.now(timezone.utc).isoformat(), 'competitions': comps}
    import os
    path = os.path.join(os.path.dirname(__file__), '..', 'fixtures.json')
    try:
        with open(path, encoding='utf-8') as fh:
            old = json.load(fh)
    except Exception:
        old = None
    if old is not None and old.get('competitions') == comps:
        print('fixtures unchanged', file=sys.stderr)
        print('RESULT=nochange')
        return
    with open(path, 'w', encoding='utf-8') as fh:
        json.dump(out, fh, ensure_ascii=False)
    print(f"wrote {len(comps)} competitions -> fixtures.json", file=sys.stderr)
    print('RESULT=updated')

if __name__ == '__main__':
    main()
