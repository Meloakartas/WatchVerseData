#!/usr/bin/env python3
"""Ajoute à chaque univers de univers.json la liste des univers liés (crossovers).

Source : scripts/links.json (liste éditée à la main, une entrée par paire
d'univers, avec les titres qui font le lien). Le champ `links` est recalculé
entièrement à chaque exécution, dans les deux sens.
Usage : python3 scripts/links.py [univers.json] [scripts/links.json]
"""
import json, os, sys
PATH = sys.argv[1] if len(sys.argv) > 1 else 'univers.json'
LINKS = sys.argv[2] if len(sys.argv) > 2 else os.path.join(os.path.dirname(__file__), 'links.json')
data = json.load(open(PATH, encoding='utf-8'))
U = {u['id']: u for u in data['universes']}
items = {}
for u in data['universes']:
    for i in u['items']:
        items[(i['media_type'], i['tmdb_id'])] = (u['id'], i)
for u in data['universes']:
    u['links'] = []
for l in json.load(open(LINKS, encoding='utf-8')):
    a, b = U[l['a']], U[l['b']]
    via = []
    for v in l['via']:
        found = items.get((v['media_type'], v['tmdb_id']))
        if not found:
            raise SystemExit(f'titre introuvable dans univers.json : {v}')
        uid, it = found
        e = {'universe': uid, 'media_type': it['media_type'], 'tmdb_id': it['tmdb_id']}
        title, rd, rel = it['title'], it['release_date'], it['released']
        if v.get('season'):
            e['season'] = v['season']; title = f"{title} – Saison {v['season']}"
            rd, rel = v['release_date'], v['release_date'] <= __import__('datetime').date.today().isoformat()
        e.update({'title': title, 'release_date': rd, 'released': rel, 'note': v['note']})
        via.append(e)
    via.sort(key=lambda e: e['release_date'] or '9999')
    a['links'].append({'universe': b['id'], 'name': b['name'], 'via': via})
    b['links'].append({'universe': a['id'], 'name': a['name'], 'via': via})
for u in data['universes']:
    u['links'].sort(key=lambda x: x['universe'])
    # titres d'autres univers qui font le lien : à insérer à leur date dans la liste de cet univers
    seen, cx = set(), []
    for l in u['links']:
        for v in l['via']:
            k = (v['media_type'], v['tmdb_id'], v.get('season'))
            if v['universe'] != u['id'] and k not in seen:
                seen.add(k); cx.append(v)
    u['crossover_items'] = sorted(cx, key=lambda e: e['release_date'] or '9999')
json.dump(data, open(PATH, 'w', encoding='utf-8'), ensure_ascii=False, indent=2)
print({u['id']: [x['universe'] for x in u['links']] for u in data['universes'] if u['links']})
