-- Schéma de la base « recettes végétariennes » (PostgreSQL 18)
-- Applications : recettes végétariennes classées par saison.
SET client_encoding = 'UTF8';

BEGIN;

-- ---------------------------------------------------------------------------
-- Référentiels
-- ---------------------------------------------------------------------------

CREATE TABLE IF NOT EXISTS saisons (
    id_saison  SMALLINT PRIMARY KEY,
    nom        VARCHAR(20) NOT NULL UNIQUE CHECK (nom IN ('Printemps', 'Été', 'Automne', 'Hiver')),
    -- Mois concernés (1 = janvier, 12 = décembre), y compris chevauchement d'année.
    mois       INTEGER[] NOT NULL CHECK (cardinality(mois) BETWEEN 1 AND 12)
);

CREATE TABLE IF NOT EXISTS categories (
    id_categorie SMALLINT PRIMARY KEY,
    nom          VARCHAR(40) NOT NULL UNIQUE
);

CREATE TABLE IF NOT EXISTS unite_mesures (
    code  VARCHAR(10) PRIMARY KEY,
    libelle VARCHAR(30) NOT NULL UNIQUE
);

CREATE TABLE IF NOT EXISTS tags (
    id_tag SMALLINT PRIMARY KEY,
    nom    VARCHAR(40) NOT NULL UNIQUE
);

CREATE TABLE IF NOT EXISTS ingredients (
    id_ingredient SERIAL PRIMARY KEY,
    nom           VARCHAR(100) NOT NULL UNIQUE,
    famille       VARCHAR(40) NOT NULL
);

-- ---------------------------------------------------------------------------
-- Recettes
-- ---------------------------------------------------------------------------

CREATE TABLE IF NOT EXISTS recettes (
    id_recette            SERIAL PRIMARY KEY,
    titre                 VARCHAR(150) NOT NULL UNIQUE,
    description           TEXT,
    id_categorie          SMALLINT NOT NULL REFERENCES categories(id_categorie),
    difficulte            VARCHAR(10) NOT NULL CHECK (difficulte IN ('Facile', 'Moyen', 'Difficile')),
    temps_preparation_min INTEGER NOT NULL CHECK (temps_preparation_min >= 0),
    temps_cuisson_min     INTEGER NOT NULL DEFAULT 0 CHECK (temps_cuisson_min >= 0),
    nombre_portions       SMALLINT NOT NULL CHECK (nombre_portions > 0),
    source_url            TEXT,
    cree_le               TIMESTAMPTZ NOT NULL DEFAULT now()
);

-- Une recette est associée à une ou plusieurs saisons (relations N-N).
CREATE TABLE IF NOT EXISTS recette_saisons (
    id_recette INTEGER NOT NULL REFERENCES recettes(id_recette) ON DELETE CASCADE,
    id_saison  SMALLINT NOT NULL REFERENCES saisons(id_saison) ON DELETE RESTRICT,
    PRIMARY KEY (id_recette, id_saison)
);

CREATE TABLE IF NOT EXISTS recette_ingredients (
    id_ligne       SERIAL PRIMARY KEY,
    id_recette     INTEGER NOT NULL REFERENCES recettes(id_recette) ON DELETE CASCADE,
    id_ingredient  INTEGER NOT NULL REFERENCES ingredients(id_ingredient) ON DELETE RESTRICT,
    quantite       NUMERIC(8,2) CHECK (quantite IS NULL OR quantite > 0),
    code_unite     VARCHAR(10) REFERENCES unite_mesures(code),
    preparation    TEXT, -- ex. « émincé », « rincé », « facultatif »
    UNIQUE (id_recette, id_ingredient, preparation)
);

CREATE TABLE IF NOT EXISTS recette_etapes (
    id_recette  INTEGER NOT NULL REFERENCES recettes(id_recette) ON DELETE CASCADE,
    numero      SMALLINT NOT NULL CHECK (numero > 0),
    instruction TEXT NOT NULL,
    PRIMARY KEY (id_recette, numero)
);

CREATE TABLE IF NOT EXISTS recette_tags (
    id_recette INTEGER NOT NULL REFERENCES recettes(id_recette) ON DELETE CASCADE,
    id_tag     SMALLINT NOT NULL REFERENCES tags(id_tag) ON DELETE RESTRICT,
    PRIMARY KEY (id_recette, id_tag)
);

-- ---------------------------------------------------------------------------
-- Index de recherche courants
-- ---------------------------------------------------------------------------

CREATE INDEX IF NOT EXISTS idx_recettes_categorie ON recettes(id_categorie);
CREATE INDEX IF NOT EXISTS idx_recettes_difficulte ON recettes(difficulte);
CREATE INDEX IF NOT EXISTS idx_recette_ingredients_ingredient ON recette_ingredients(id_ingredient);
CREATE INDEX IF NOT EXISTS idx_recette_tags_tag ON recette_tags(id_tag);

COMMIT;
