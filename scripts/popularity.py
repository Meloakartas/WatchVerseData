#!/usr/bin/env python3
"""Trie univers.json par popularité.

Score d'un univers = nombre de vues des articles Wikipedia anglais de tous ses
titres (films et séries, chaque article compté une fois) sur les 12 derniers
mois complets. Les articles sont trouvés via Wikidata à partir des ID TMDB
(P4947 films, P4983 séries) ; les vues viennent de l'API Pageviews de Wikimedia
(agent=user, hors robots).

Usage : python3 scripts/popularity.py [chemin/vers/univers.json]
"""
import datetime, json, subprocess, sys, time, urllib.parse

PATH = sys.argv[1] if len(sys.argv) > 1 else 'univers.json'
UA = 'WatchVerseData/1.0 (monthly popularity ranking; low volume)'

def curl(args):
    for attempt in range(5):
        r = subprocess.run(['curl', '-s', '-m', '120', '-A', UA, '-w', '\n%{http_code}'] + args,
                           capture_output=True, text=True).stdout
        body, _, code = r.rpartition('\n')
        if code == '200':
            return body
        if code == '404':
            return None
        time.sleep(5 * (attempt + 1))
    raise SystemExit(f'échec réseau ({code}) : {args[-1][:80]}')

def sitelinks(prop, ids):
    out = {}
    ids = sorted(ids)
    for i in range(0, len(ids), 300):
        vals = ' '.join(f'"{x}"' for x in ids[i:i + 300])
        q = (f'SELECT ?id ?art WHERE {{ VALUES ?id {{ {vals} }} ?s wdt:{prop} ?id . '
             '?art schema:about ?s ; schema:isPartOf <https://en.wikipedia.org/> . }')
        d = json.loads(curl(['-H', 'Accept: application/sparql-results+json',
                             '--data-urlencode', 'query=' + q, 'https://query.wikidata.org/sparql']))
        for b in d['results']['bindings']:
            out[b['id']['value']] = b['art']['value'].split('/wiki/')[1]
        time.sleep(1)
    return out

def views(article, start, end):
    url = ('https://wikimedia.org/api/rest_v1/metrics/pageviews/per-article/en.wikipedia/all-access/user/'
           f'{article}/monthly/{start}/{end}')
    body = curl([url])
    time.sleep(0.15)
    return sum(x['views'] for x in json.loads(body)['items']) if body else 0

data = json.load(open(PATH, encoding='utf-8'))
today = datetime.date.today()
last = today.replace(day=1) - datetime.timedelta(days=1)          # fin du mois précédent
first = (last.replace(day=1) - datetime.timedelta(days=335)).replace(day=1)  # 12 mois
start, end = first.strftime('%Y%m%d') + '00', last.strftime('%Y%m%d') + '00'

mv = {str(i['tmdb_id']) for u in data['universes'] for i in u['items'] if i['media_type'] == 'movie'}
tv = {str(i['tmdb_id']) for u in data['universes'] for i in u['items'] if i['media_type'] == 'tv'}
art = {('movie', k): v for k, v in sitelinks('P4947', mv).items()}
art.update({('tv', k): v for k, v in sitelinks('P4983', tv).items()})
import os
CACHE = os.environ.get('VIEWS_CACHE')
cache = json.load(open(CACHE)) if CACHE and os.path.exists(CACHE) else {}
if os.environ.get('DUMP_ARTICLES'):
    json.dump(sorted(set(art.values())), open(os.environ['DUMP_ARTICLES'], 'w')); print(start, end); raise SystemExit
try:
  for u in data['universes']:
    arts = {art[(i['media_type'], str(i['tmdb_id']))] for i in u['items'] if (i['media_type'], str(i['tmdb_id'])) in art}
    for a in arts:
        if a not in cache:
            cache[a] = views(a, start, end)
    u['popularity'] = {'score': sum(cache[a] for a in arts), 'articles': len(arts)}
except SystemExit as e:
    # API indisponible (429...) : on garde l'ordre précédent, les nouveaux univers vont à la fin
    print('Vues indisponibles, ordre précédent conservé :', e)
    for u in data['universes']:
        u.setdefault('popularity', {'score': 0, 'articles': 0})
    data['universes'].sort(key=lambda u: u.get('rank', 10**6))
    for n, u in enumerate(data['universes'], 1):
        u['rank'] = n
    json.dump(data, open(PATH, 'w', encoding='utf-8'), ensure_ascii=False, indent=2)
    raise SystemExit(0)

data['universes'].sort(key=lambda u: (-u['popularity']['score'], u['id']))
for n, u in enumerate(data['universes'], 1):
    u['rank'] = n
# rank et popularity juste après id/name pour la lisibilité
data['universes'] = [{**{k: u[k] for k in ('rank', 'id', 'name', 'emoji')}, **{k: v for k, v in u.items() if k not in ('rank', 'id', 'name', 'emoji')}} for u in data['universes']]
pop = {'method': "Vues Wikipedia (anglais, hors robots) cumulées sur les articles de tous les titres de l'univers",
                      'period': f'{first.isoformat()}/{last.isoformat()}', 'source': 'Wikidata + Wikimedia Pageviews API'}
data = {'schema_version': data['schema_version'], 'updated_at': data['updated_at'], 'count': len(data['universes']),
        'popularity': pop, 'universes': data['universes']}
json.dump(data, open(PATH, 'w', encoding='utf-8'), ensure_ascii=False, indent=2)
print('top 10 :', [(u['name'], u['popularity']['score']) for u in data['universes'][:10]])
print('sans article :', [u['name'] for u in data['universes'] if u['popularity']['articles'] == 0])
