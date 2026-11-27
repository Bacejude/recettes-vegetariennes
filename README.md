# Recettes végétariennes — version Vercel

Application web statique + functions serverless Python, connectée à une base PostgreSQL hébergée via `DATABASE_URL`.

## Structure

- `public/` : interface (HTML/CSS/JS), servie à la racine.
- `api/filters.py`, `api/stats.py`, `api/recipes.py`, `api/recipes/[id].py` : endpoints JSON.
- `api/_db.py` : connexion PostgreSQL et requêtes partagées.
- `db/schema.sql`, `db/seed.sql` : schéma et données à importer dans la base hébergée.
- `requirements.txt` : `psycopg[binary]`.

## Déploiement

1. Créer une base PostgreSQL hébergée (Neon, Supabase, Vercel Marketplace…).
2. Importer `db/schema.sql` puis `db/seed.sql` dans cette base.
3. Définir la variable d'environnement Vercel `DATABASE_URL` avec la chaîne de connexion (y compris `?sslmode=require` si nécessaire).
4. Pousser ce dossier sur le dépôt GitHub `Bacejude/recettes-vegetariennes`.
5. Importer le dépôt dans Vercel, ou `vercel --prod` après `vercel link`.

## Développement local (données hébergées)

```powershell
$env:DATABASE_URL = 'postgres://…'
python -m http.server 8765 --directory public   # interface seule (les /api ne fonctionnent pas)
```

Pour tester les functions localement, utiliser `vercel dev` (nécessite `vercel link`).

## Sécurité

La base locale Windows utilisée jusqu'ici fonctionnait en authentification `trust` et sur `localhost` uniquement. La version hébergée doit utiliser un **mot de passe** et TLS ; ne jamais publier `DATABASE_URL` dans le dépôt (fichier `.env` ignoré par Git).
