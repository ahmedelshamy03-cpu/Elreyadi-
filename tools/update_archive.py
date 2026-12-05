#!/usr/bin/env python3
"""Split the news feed into a small latest feed (data.json) plus one archive
file per day (archive/YYYY-MM-DD.json), so the first page load stays light and
older days are fetched only when the reader asks for them.

Usage: python3 update_archive.py [--keep 200]
Merges the items already in data.json and in archive/*.json with the items
passed in by the caller (when imported), then rewrites both.
"""
import json
import os
import sys
from collections import defaultdict
from datetime import datetime, timezone

KEEP = 200
BASE = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))


def _key(it):
    return (it.get('l') or '') + '|' + (it.get('t') or '')


def load_items(path):
    try:
        with open(path, encoding='utf-8') as fh:
            return json.load(fh).get('items', [])
    except Exception:
        return []


def load_archive(arch_dir):
    items = []
    if not os.path.isdir(arch_dir):
        return items
    for name in sorted(os.listdir(arch_dir)):
        if not name.endswith('.json'):
            continue
        try:
            with open(os.path.join(arch_dir, name), encoding='utf-8') as fh:
                items.extend(json.load(fh).get('items', []))
        except Exception:
            continue
    return items


def day_of(it):
    ts = it.get('ts') or ''
    return ts[:10] or datetime.now(timezone.utc).strftime('%Y-%m-%d')


def split(new_items, base_dir=BASE, keep=KEEP):
    data_path = os.path.join(base_dir, 'data.json')
    arch_dir = os.path.join(base_dir, 'archive')

    old = load_items(data_path)
    archived = load_archive(arch_dir)

    seen = set()
    merged = []
    for it in sorted(new_items + old + archived, key=lambda x: x.get('ts') or '', reverse=True):
        if not it.get('l'):
            continue
        k = _key(it)
        if k in seen:
            continue
        seen.add(k)
        merged.append(it)

    latest, older = merged[:keep], merged[keep:]

    by_day = defaultdict(list)
    for it in older:
        by_day[day_of(it)].append(it)

    os.makedirs(arch_dir, exist_ok=True)
    written = 0
    for day, day_items in by_day.items():
        path = os.path.join(arch_dir, day + '.json')
        existing = load_items(path)
        keys = {_key(x) for x in existing}
        for it in day_items:
            if _key(it) not in keys:
                existing.append(it)
                keys.add(_key(it))
                written += 1
        existing.sort(key=lambda x: x.get('ts') or '', reverse=True)
        with open(path, 'w', encoding='utf-8') as fh:
            json.dump({'date': day, 'items': existing}, fh, ensure_ascii=False, indent=1)

    days = sorted(
        [f[:-5] for f in os.listdir(arch_dir) if f.endswith('.json')],
        reverse=True,
    )

    data = {
        'generated': datetime.now(timezone.utc).isoformat(),
        'items': latest,
        'archive': days,
    }
    with open(data_path, 'w', encoding='utf-8') as fh:
        json.dump(data, fh, ensure_ascii=False, indent=1)
    return len(latest), days, written


def main():
    keep = KEEP
    if '--keep' in sys.argv:
        keep = int(sys.argv[sys.argv.index('--keep') + 1])
    latest, days, written = split([], BASE, keep)
    print(f'data.json: {latest} latest items; archive: {len(days)} days, {written} new archived items')
    for d in days[:10]:
        print('  ', d)


if __name__ == '__main__':
    main()
