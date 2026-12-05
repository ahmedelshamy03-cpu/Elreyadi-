"""Rewrite links already sitting in data.json and the archive files.

Used after the link fix lands, so items fetched before it also open the
publisher's page instead of an app-install interstitial.
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import update_feeds as uf  # noqa: E402

BASE = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))


def fix_file(path):
    try:
        with open(path, encoding='utf-8') as fh:
            data = json.load(fh)
    except Exception:
        return 0, 0
    items = data.get('items') or []
    changed = 0
    seen = set()
    keep = []
    for it in items:
        old = it.get('l') or ''
        new = uf.clean_link(old)
        if new != old:
            it['l'] = new
            changed += 1
        key = new + '|' + (it.get('t') or '')
        if key in seen:
            continue
        seen.add(key)
        keep.append(it)
    dropped = len(items) - len(keep)
    if changed or dropped:
        data['items'] = keep
        with open(path, 'w', encoding='utf-8') as fh:
            json.dump(data, fh, ensure_ascii=False, separators=(',', ':'))
    return changed, dropped


total_c = total_d = 0
for name in ['data.json'] + ['archive/' + f for f in sorted(os.listdir(os.path.join(BASE, 'archive')))]:
    path = os.path.join(BASE, name)
    if not os.path.isfile(path):
        continue
    c, d = fix_file(path)
    if c or d:
        print('%-26s links fixed %-4d duplicates removed %d' % (name, c, d))
    total_c += c
    total_d += d
print('TOTAL links fixed %d, duplicates removed %d' % (total_c, total_d))
