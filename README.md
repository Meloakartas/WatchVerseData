# WatchVerseData

Données publiques lues par l'application Watchverse : tops « all time » films et séries, et univers ciné/séries. Tous les titres sont identifiés par leur ID TMDB. Les affiches, résumés, genres, etc. viennent de TMDB côté app.

Mise à jour automatique une fois par mois (le 1er).

## URL

| Fichier | URL |
|---|---|
| index | https://raw.githubusercontent.com/Meloakartas/WatchVerseData/main/index.json |
| Top films | https://raw.githubusercontent.com/Meloakartas/WatchVerseData/main/top_films.json |
| Top séries | https://raw.githubusercontent.com/Meloakartas/WatchVerseData/main/top_series.json |
| Univers | https://raw.githubusercontent.com/Meloakartas/WatchVerseData/main/univers.json |

## Usage conseillé

1. Télécharger `index.json` (léger). Si `updated_at` est identique à la valeur en cache, garder le cache.
2. Sinon, télécharger les fichiers listés dans `files` et remplacer le cache.
3. `schema_version` change uniquement si la structure change de manière incompatible.

## top_films.json / top_series.json

```json
{
  "schema_version": 1,
  "updated_at": "2026-12-16T19:30:00Z",
  "type": "movie",                // "movie" ou "tv"
  "source": { "name": "IMDb Top 250", "kind": "all_time", "url": "...", "method": "..." },
  "count": 250,
  "items": [
    {
      "rank": 1,
      "tmdb_id": 278,
      "media_type": "movie",      // "movie" -> /movie/{id}, "tv" -> /tv/{id}
      "imdb_id": "tt0111161",
      "title": "Les Évadés",      // titre français si connu
      "original_title": "The Shawshank Redemption",
      "year": 1994,
      "imdb_rating": 9.3,
      "imdb_votes": 3274414
    }
  ]
}
```

### Mise à jour des tops

La source est la liste Top 250 d'IMDb telle quelle ([films](https://www.imdb.com/chart/top/), [séries](https://www.imdb.com/chart/toptv/)). On reporte uniquement ses vrais changements : entrées, sorties, changements d'ordre.

- **Ne jamais recalculer l'ordre** à partir des notes et des votes : IMDb ne publie pas toute sa formule, et le résultat s'écarte de la vraie liste.
- **Ne jamais déplacer, ajouter ou retirer un titre d'après un article ou une recherche.** Seule une copie complète et datée de la liste IMDb fait foi.
- IMDb refuse la lecture automatique depuis le cloud (403) : ne pas contourner. La copie est fournie par le propriétaire du dépôt (les deux pages enregistrées depuis son navigateur).
- Sans copie plus récente que le `updated_at` des tops, laisser `top_films.json` et `top_series.json` inchangés et le dire dans le bilan.
- Avec une copie : comparer par `imdb_id`, reprendre l'ordre, les notes et les votes de la liste, trouver le `tmdb_id` des entrées, puis renuméroter `rank`. Les votes affichés sur la page sont arrondis : prendre le nombre exact dans `title.ratings.tsv.gz` (datasets.imdbws.com).
- Quand plusieurs fiches IMDb correspondent à une même série TMDB (Dragon Ball Z, La Vipère noire…), garder seulement la mieux classée. Le top séries compte donc moins de 250 titres.
- **Rappel à chaque bilan mensuel** : donner la date de la dernière liste reçue (`updated_at` des tops) et rappeler au propriétaire qu'il peut enregistrer les deux pages ci-dessus (Ctrl+S) et les déposer dans le projet pour rafraîchir les tops. Il le fait de temps en temps, pas forcément chaque mois.

## univers.json

```json
{
  "schema_version": 3,
  "updated_at": "...",
  "count": 209,
  "popularity": { "method": "...", "source": "...", "computed_on": "2026-12-17" },
  "universes": [                                 // triés par popularité décroissante
    {
      "rank": 1,                                 // rang de popularité (1 = le plus populaire)
      "id": "monde-des-sorciers-harry-potter",   // identifiant stable
      "name": "Monde des sorciers (Harry Potter)",
      "emoji": "🧙",
      "kind": "mixed",                           // "movie", "tv" ou "mixed"
      "status": "upcoming_releases",             // ou "no_announced_release"
      "popularity": { "score": 7621839, "titles": 13 },   // somme des votes IMDb
      "tmdb_collection_id": 1241,                // collection TMDB principale, ou null
      "tmdb_collection_ids": [1241],             // collection TMDB du premier film, même partielle
      "poster": {
        "flagship": { "media_type": "movie", "tmdb_id": 671 },   // premier titre sorti
        "latest":   { "media_type": "movie", "tmdb_id": 338953 } // dernier titre sorti
      },
      "first_release_date": "2001-12-05",
      "last_release_date": "2022-04-13",
      "next_release": { "media_type": "tv", "tmdb_id": 224377, "title": "...", "release_date": "2026-12-25", "date_precision": "day" },
      "counts": { "movies": 12, "tv_series": 1, "upcoming": 1 },
      "items": [
        {
          "order": 1,                 // ordre chronologique de sortie (films et saisons mélangés)
          "media_type": "movie",
          "tmdb_id": 671,
          "title": "Harry Potter à l'école des sorciers",
          "release_date": "2001-12-05",   // "YYYY-MM-DD" ou "YYYY"
          "date_precision": "day",        // "day" ou "year"
          "released": true,
          "note": "..."                   // optionnel
        },
        {
          "order": 13,
          "media_type": "tv",
          "tmdb_id": 211684,              // ID de la SÉRIE TMDB (une entrée par série)
          "title": "Daryl Dixon",
          "release_date": "2023-09-10",   // première diffusion de la série
          "date_precision": "day",
          "released": true,
          "upcoming_season": { "season": 4, "release_date": "2027-02-21", "date_precision": "day", "note": "..." }  // optionnel
        }
      ],
      "links": [                    // univers liés par un crossover (voir plus bas)
        {
          "universe": "x-men-fox", "name": "X-Men (Fox)",
          "via": [
            { "universe": "marvel-mcu", "media_type": "movie", "tmdb_id": 533535, "title": "Deadpool & Wolverine",
              "release_date": "2024-07-24", "released": true, "note": "..." }
          ]
        }
      ],
      "crossover_items": [          // titres d'AUTRES univers à insérer à leur date dans la liste de celui-ci
        { "universe": "marvel-mcu", "media_type": "movie", "tmdb_id": 634649, "title": "Spider-Man: No Way Home",
          "release_date": "2021-12-15", "released": true, "note": "..." }
      ],
      "announcements": [            // projets annoncés pas encore présents sur TMDB (pas d'ID)
        { "title": "...", "release_date": "2028", "date_precision": "year", "note": "..." }
      ]
    }
  ]
}
```

### Ordre des univers (popularité)

`universes` est trié par `rank`. Le score est la somme des votes IMDb de tous les titres de l'univers (chaque film ou série compté une fois, les saisons partagent les votes de leur série), comme pour les tops. Votes : fichier officiel IMDb `title.ratings.tsv.gz` (datasets.imdbws.com) ; correspondance TMDB → IMDb via Wikidata. Recalcul : `python3 scripts/popularity.py univers.json` (voir « Après chaque mise à jour ») ; si une source est indisponible, le script conserve l'ordre précédent et place les nouveaux univers à la fin.

### Univers liés (crossovers)

`links` liste, dans les deux sens, les autres univers reliés à celui-ci par un crossover. Chaque lien donne les titres qui font la connexion (`via`, avec l'univers où se trouve ce titre, sa date et une note). Les univers ne sont pas fusionnés.

Exemple : pour être à jour avant Avengers: Doomsday (MCU), suis les `links` du MCU dont un titre `via` sort avant (ou est) Doomsday : X-Men (Fox) et Spider-Man (hors MCU). Les titres de ces univers sortis avant le titre visé sont les rattrapages conseillés.

#### Affichage conseillé dans l'appli

- **Fiche d'un univers, en bas : section « Univers liés »**. Une carte par entrée de `links`, avec le nom, l'affiche de l'univers lié (même règle que sur la page Univers) et « via » suivi du ou des titres. Un appui ouvre la fiche de cet univers.
- **Dans la grille de l'univers : titres croisés**. Insère les entrées de `crossover_items` à leur `release_date` parmi les `items`, avec un badge (ex. « Crossover · MCU »). Exemple : Spider-Man: No Way Home apparaît en 2021 dans la grille Spider-Man (hors MCU), et Deadpool & Wolverine en 2024 dans celle des X-Men. Un appui ouvre la fiche TMDB du titre (`/movie/{id}`, ou `/tv/{id}/season/{season}` quand l'entrée a un champ `season`). Conseil : ne les compte pas dans le pourcentage de progression de l'univers, puisqu'ils appartiennent à un autre.
- **« Que voir avant X ? »** : prends les `links` de l'univers de X dont un titre `via` sort avant ou avec X ; les titres de ces univers liés sortis avant X sont les rattrapages.

La liste des liens est maintenue à la main dans `scripts/links.json` (une entrée par paire d'univers) et appliquée par `python3 scripts/links.py univers.json`.

### Quels univers sont inclus

La liste est impartiale et ne dépend d'aucune bibliothèque personnelle. Un univers est une saga ou une franchise que Wikidata décrit comme telle (propriétés « fait partie de la série » P179 ou « franchise » P8345), qui compte au moins 2 titres sur TMDB et dont les titres cumulent au moins **300 000 votes IMDb**.

Corrections manuelles appliquées :
- on écarte les simples catalogues (filmographies de studio, listes, « classiques Disney »…), les trilogies purement thématiques d'un réalisateur (Trois couleurs, trilogie Cornetto…) et les remakes d'une même œuvre sans continuité ;
- on écarte les documentaires, making-of, courts-métrages promotionnels et web-séries, sauf quand les courts-métrages sont l'œuvre principale (Wallace et Gromit) ;
- un même univers éclaté en plusieurs fiches Wikidata est fusionné (Dragon Ball, nouveau DCU rangé dans DC) ;
- une grande franchise absente de Wikidata est gardée si elle dépasse le seuil (Gladiator, Conjuring, Le Roi lion…) ;
- un titre sans date connue n'est pas ajouté tant qu'il n'a pas de date.

Lors de la mise à jour mensuelle : ajouter un univers qui atteint le seuil, puis lancer `scripts/links.py` et `scripts/popularity.py`.

**Ne jamais retirer un univers automatiquement.** Les votes IMDb se cumulent : un score qui baisse vient presque toujours d'une erreur de calcul (ID IMDb manquant ou modifié sur Wikidata, par exemple). Dans ce cas, garder l'univers et signaler la baisse dans le bilan ; seul le propriétaire du dépôt décide d'un retrait.

## Après chaque mise à jour de univers.json

Lancer, dans cet ordre : `python3 scripts/links.py univers.json` puis `python3 scripts/popularity.py univers.json`. Tout nouveau crossover confirmé entre deux univers (film ou saison qui fait se rencontrer leurs personnages) s'ajoute dans `scripts/links.json`.

### Séries : saisons lues sur TMDB

Une série n'apparaît qu'une fois dans `items` (`media_type: "tv"`), à la date de sa première diffusion. Les saisons, leurs dates et leurs affiches se lisent sur TMDB, qui fait foi : `GET /3/tv/{tmdb_id}` (tableau `seasons` avec `season_number`, `air_date`, `poster_path` ; ignore la saison 0 « spéciaux »), puis `GET /3/tv/{tmdb_id}/season/{n}` si besoin du détail. Pour un ordre chronologique fin, l'appli peut remplacer l'entrée de la série par une entrée par saison, triée par `air_date` parmi les films.

`upcoming_season` (optionnel) signale une saison annoncée avec sa date, même si TMDB ne l'a pas encore ; `next_release` de l'univers en tient compte (avec un champ `season`).

### Affiche d'un univers

1. Si `tmdb_collection_id` n'est pas null : `GET /3/collection/{id}` → `poster_path` / `backdrop_path`.
2. Sinon : l'affiche de `poster.latest` (ou `poster.flagship` si tu préfères l'affiche iconique) via `/3/movie/{id}` ou `/3/tv/{id}`.
