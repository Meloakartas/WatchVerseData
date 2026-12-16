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

## univers.json

```json
{
  "schema_version": 1,
  "updated_at": "...",
  "count": 158,
  "universes": [
    {
      "id": "monde-des-sorciers-harry-potter",   // identifiant stable
      "name": "Monde des sorciers (Harry Potter)",
      "emoji": "🧙",
      "kind": "mixed",                           // "movie", "tv" ou "mixed"
      "status": "upcoming_releases",             // ou "no_announced_release"
      "tmdb_collection_id": 1241,                // collection TMDB principale, ou null
      "tmdb_collection_ids": [1241],             // collection TMDB du premier film, même partielle
      "poster": {
        "flagship": { "media_type": "movie", "tmdb_id": 671 },   // premier titre sorti
        "latest":   { "media_type": "movie", "tmdb_id": 338953 } // dernier titre sorti
      },
      "first_release_date": "2001-12-05",
      "last_release_date": "2022-04-13",
      "next_release": { "media_type": "tv", "tmdb_id": 224377, "title": "...", "release_date": "2026-12-25", "date_precision": "day" },
      "counts": { "movies": 11, "tv": 1, "upcoming": 1 },
      "items": [
        {
          "order": 1,                 // ordre chronologique de sortie
          "media_type": "movie",
          "tmdb_id": 671,
          "title": "Harry Potter à l'école des sorciers",
          "release_date": "2001-12-05",   // "YYYY-MM-DD" ou "YYYY"
          "date_precision": "day",        // "day" ou "year"
          "released": true,
          "season": 4,                    // optionnel, séries : saison concernée
          "note": "..."                   // optionnel
        }
      ],
      "announcements": [            // projets annoncés pas encore présents sur TMDB (pas d'ID)
        { "title": "...", "release_date": "2028", "date_precision": "year", "note": "..." }
      ]
    }
  ]
}
```

### Affiche d'un univers

1. Si `tmdb_collection_id` n'est pas null : `GET /3/collection/{id}` → `poster_path` / `backdrop_path`.
2. Sinon : l'affiche de `poster.latest` (ou `poster.flagship` si tu préfères l'affiche iconique) via `/3/movie/{id}` ou `/3/tv/{id}`.
