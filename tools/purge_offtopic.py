#!/usr/bin/env python3
"""Remove off-topic items (politics/general news) that slipped through the
sports filter from general-news feeds, from data.json and archive/*.json."""
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import update_feeds as uf  # noqa: E402

BASE = os.path.abspath(os.path.join(HERE, '..'))
GENERAL = {name for name, _url, sports_only in uf.FEEDS if not sports_only}
SPORTY = re.compile(r'كرة|مباراة|منتخب|الدوري|كأس|ملعب|لاعب|مدرب|هدف')


def bad(it):
    if it.get('src') not in GENERAL:
        return False
    title = it.get('t') or ''
    if not uf.GEN_SPORT.search(title):
        return True
    if (uf.POLITICS.search(title) or uf.CULTURE.search(title)) and not uf.FOOTBALL_CORE.search(title):
        return True
    return False


def main():
    removed = 0
    arch = os.path.join(BASE, 'archive')
    if os.path.isdir(arch):
        for name in sorted(os.listdir(arch)):
            if not name.endswith('.json'):
                continue
            path = os.path.join(arch, name)
            with open(path, encoding='utf-8') as fh:
                d = json.load(fh)
            keep = [i for i in d.get('items', []) if not bad(i)]
            removed += len(d.get('items', [])) - len(keep)
            if keep:
                d['items'] = keep
                with open(path, 'w', encoding='utf-8') as fh:
                    json.dump(d, fh, ensure_ascii=False, indent=1)
            else:
                os.remove(path)

    data_path = os.path.join(BASE, 'data.json')
    with open(data_path, encoding='utf-8') as fh:
        d = json.load(fh)
    keep = [i for i in d.get('items', []) if not bad(i)]
    removed += len(d.get('items', [])) - len(keep)
    d['items'] = keep
    with open(data_path, 'w', encoding='utf-8') as fh:
        json.dump(d, fh, ensure_ascii=False, indent=1)
    print(f'removed {removed} off-topic items')


if __name__ == '__main__':
    main()
