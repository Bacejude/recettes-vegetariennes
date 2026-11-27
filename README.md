# Recettes végétariennes — version Vercel

Application déployée sur Vercel : interface statique + une function Python WSGI connectée à Neon PostgreSQL.

- Production : https://recettes-vegetariennes-vercel.vercel.app
- Dépôt : https://github.com/Bacejude/recettes-vegetariennes
- Base : ressource Neon `recettes-vegetariennes-db` connectée au projet Vercel (variable `DATABASE_URL`)

## Structure

- `public/` : interface (HTML/CSS/JS), servie à la racine.
- `api/index.py` : application WSGI unique, route `/api/filters`, `/api/stats`, `/api/recipes`, `/api/recipes/<id>`.
- `api/_db.py` : connexion PostgreSQL et requêtes partagées.
- `db/schema.sql`, `db/seed.sql` : schéma et données importés dans Neon.
- `pyproject.toml` : entrypoint Vercel (`api.index:application`) et dépendance `psycopg[binary]`.
- `import-db.ps1` : import local du schéma et des données dans Neon via `psql` (lit `.env.local`, non versionné).

## Redéployer

Les variables d'environnement sont injectées par l'intégration Neon. Après modification du code :

```powershell
vercel --prod --yes
```

La connexion Git est en place : chaque push sur `main` déclenche un déploiement automatique.

## Sécurité

Ne jamais committer `.env.local` (il contient `DATABASE_URL`). Le fichier est ignoré par Git.
