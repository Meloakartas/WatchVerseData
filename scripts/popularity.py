#!/usr/bin/env python3
"""Trie univers.json par popularité IMDb.

Score d'un univers = somme des votes IMDb (numVotes) de tous ses titres, chaque
film ou série compté une fois (les saisons d'une série partagent ses votes).
Les ID IMDb sont trouvés via Wikidata à partir des ID TMDB (P4947 films,
P4983 séries, P345 IMDb) ; les votes viennent du fichier officiel IMDb
title.ratings.tsv.gz (https://datasets.imdbws.com/, mis à jour chaque jour).

Usage : python3 scripts/popularity.py [chemin/vers/univers.json]
Si une source est indisponible, l'ordre précédent est conservé et les
nouveaux univers sont placés à la fin.
"""
import datetime, gzip, io, json, subprocess, sys, time

PATH = sys.argv[1] if len(sys.argv) > 1 else 'univers.json'
UA = 'WatchVerseData/1.0 (monthly popularity ranking; low volume)'

def curl(args, binary=False):
    for attempt in range(4):
        r = subprocess.run(['curl', '-s', '-m', '300', '-A', UA, '-w', '\n%{http_code}'] + args, capture_output=True)
        body, _, code = r.stdout.rpartition(b'\n')
        if code == b'200':
            return body if binary else body.decode()
        time.sleep(10 * (attempt + 1))
    raise RuntimeError(f'échec réseau ({code.decode()}) : {args[-1][:80]}')

def imdb_ids(prop, ids):
    out = {}
    ids = sorted(ids)
    for i in range(0, len(ids), 300):
        vals = ' '.join(f'"{x}"' for x in ids[i:i + 300])
        q = f'SELECT ?id ?imdb WHERE {{ VALUES ?id {{ {vals} }} ?s wdt:{prop} ?id ; wdt:P345 ?imdb . }}'
        d = json.loads(curl(['-H', 'Accept: application/sparql-results+json',
                             '--data-urlencode', 'query=' + q, 'https://query.wikidata.org/sparql']))
        for b in d['results']['bindings']:
            if b['imdb']['value'].startswith('tt'):
                out.setdefault(b['id']['value'], b['imdb']['value'])
        time.sleep(1)
    return out

def order_key(u):
    return (-u['popularity']['score'], u['id'])

data = json.load(open(PATH, encoding='utf-8'))
try:
    mv = {str(i['tmdb_id']) for u in data['universes'] for i in u['items'] if i['media_type'] == 'movie'}
    tv = {str(i['tmdb_id']) for u in data['universes'] for i in u['items'] if i['media_type'] == 'tv'}
    imdb = {('movie', k): v for k, v in imdb_ids('P4947', mv).items()}
    imdb.update({('tv', k): v for k, v in imdb_ids('P4983', tv).items()})
    raw = gzip.decompress(curl(['https://datasets.imdbws.com/title.ratings.tsv.gz'], binary=True)).decode()
    wanted = set(imdb.values())
    votes = {}
    for line in raw.splitlines()[1:]:
        tconst, _, n = line.split('\t')
        if tconst in wanted:
            votes[tconst] = int(n)
    for u in data['universes']:
        ids = {imdb[(i['media_type'], str(i['tmdb_id']))] for i in u['items'] if (i['media_type'], str(i['tmdb_id'])) in imdb}
        u['popularity'] = {'score': sum(votes.get(t, 0) for t in ids), 'titles': len(ids)}
    data['universes'].sort(key=order_key)
    stamp = datetime.date.today().isoformat()
    pop = {'method': "Somme des votes IMDb de tous les titres de l'univers (chaque film ou série compté une fois)",
           'source': 'IMDb title.ratings (datasets.imdbws.com) + Wikidata pour la correspondance TMDB → IMDb',
           'computed_on': stamp}
except Exception as e:
    print('Source indisponible, ordre précédent conservé :', e)
    for u in data['universes']:
        u.setdefault('popularity', {'score': 0, 'titles': 0})
    data['universes'].sort(key=lambda u: u.get('rank', 10**6))
    pop = data.get('popularity')

for n, u in enumerate(data['universes'], 1):
    u['rank'] = n
data['universes'] = [{**{k: u[k] for k in ('rank', 'id', 'name', 'emoji')},
                      **{k: v for k, v in u.items() if k not in ('rank', 'id', 'name', 'emoji')}} for u in data['universes']]
data = {'schema_version': data['schema_version'], 'updated_at': data['updated_at'], 'count': len(data['universes']),
        'popularity': pop, 'universes': data['universes']}
json.dump(data, open(PATH, 'w', encoding='utf-8'), ensure_ascii=False, indent=2)
print('top 10 :', [(u['name'], u['popularity']['score']) for u in data['universes'][:10]])
print('sans ID IMDb :', [u['name'] for u in data['universes'] if not u['popularity'].get('titles')])
