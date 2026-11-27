"""Accès PostgreSQL partagé par les functions Vercel.

La connexion est fournie par la variable d'environnement DATABASE_URL
(ex. postgres://user:pass@host/db?sslmode=require).
"""
from __future__ import annotations

import json
import os

import psycopg
from psycopg.rows import dict_row

DATABASE_URL = os.environ.get("DATABASE_URL")

LIST_SQL = """
SELECT r.id_recette, r.titre, r.description, r.difficulte,
       r.temps_preparation_min + r.temps_cuisson_min AS temps_total,
       r.nombre_portions, c.nom AS categorie,
       COALESCE((SELECT json_agg(s.nom ORDER BY s.id_saison)
                 FROM recette_saisons rs JOIN saisons s ON s.id_saison = rs.id_saison
                 WHERE rs.id_recette = r.id_recette), '[]'::json) AS saisons,
       COALESCE((SELECT json_agg(t.nom ORDER BY t.id_tag)
                 FROM recette_tags rt JOIN tags t ON t.id_tag = rt.id_tag
                 WHERE rt.id_recette = r.id_recette), '[]'::json) AS tags
FROM recettes r JOIN categories c ON c.id_categorie = r.id_categorie
WHERE (%(saison)s::smallint IS NULL OR EXISTS (
          SELECT 1 FROM recette_saisons rs
          WHERE rs.id_recette = r.id_recette AND rs.id_saison = %(saison)s))
  AND (%(difficulte)s::text IS NULL OR r.difficulte = %(difficulte)s)
  AND (%(ingredient)s::integer IS NULL OR EXISTS (
          SELECT 1 FROM recette_ingredients ri
          WHERE ri.id_recette = r.id_recette AND ri.id_ingredient = %(ingredient)s))
  AND (%(tag)s::smallint IS NULL OR EXISTS (
          SELECT 1 FROM recette_tags rt
          WHERE rt.id_recette = r.id_recette AND rt.id_tag = %(tag)s))
  AND (%(max_time)s::integer IS NULL
       OR r.temps_preparation_min + r.temps_cuisson_min <= %(max_time)s)
  AND (%(q)s::text IS NULL OR (
          r.titre ILIKE '%%' || %(q)s || '%%'
          OR COALESCE(r.description, '') ILIKE '%%' || %(q)s || '%%'
          OR EXISTS (SELECT 1 FROM recette_ingredients ri
                     JOIN ingredients i ON i.id_ingredient = ri.id_ingredient
                     WHERE ri.id_recette = r.id_recette
                       AND i.nom ILIKE '%%' || %(q)s || '%%')))
ORDER BY r.titre
"""

DETAIL_SQL = """
SELECT r.id_recette, r.titre, r.description, r.difficulte,
       r.temps_preparation_min, r.temps_cuisson_min, r.nombre_portions,
       r.source_url, c.nom AS categorie,
       COALESCE((SELECT json_agg(s.nom ORDER BY s.id_saison)
                 FROM recette_saisons rs JOIN saisons s ON s.id_saison = rs.id_saison
                 WHERE rs.id_recette = r.id_recette), '[]'::json) AS saisons,
       COALESCE((SELECT json_agg(t.nom ORDER BY t.id_tag)
                 FROM recette_tags rt JOIN tags t ON t.id_tag = rt.id_tag
                 WHERE rt.id_recette = r.id_recette), '[]'::json) AS tags
FROM recettes r JOIN categories c ON c.id_categorie = r.id_categorie
WHERE r.id_recette = %s
"""

INGREDIENTS_SQL = """
SELECT i.nom, ri.quantite, um.libelle AS unite, ri.preparation
FROM recette_ingredients ri
JOIN ingredients i ON i.id_ingredient = ri.id_ingredient
LEFT JOIN unite_mesures um ON um.code = ri.code_unite
WHERE ri.id_recette = %s ORDER BY ri.id_ligne
"""

STEPS_SQL = """
SELECT numero, instruction FROM recette_etapes
WHERE id_recette = %s ORDER BY numero
"""


def rows(sql: str, params=None) -> list[dict]:
    if not DATABASE_URL:
        raise RuntimeError("DATABASE_URL n'est pas définie")
    with psycopg.connect(DATABASE_URL, row_factory=dict_row) as conn:
        with conn.cursor() as cur:
            cur.execute(sql, params)
            return [dict(row) for row in cur.fetchall()]


def first(sql: str, params=None) -> dict | None:
    result = rows(sql, params)
    return result[0] if result else None


def as_int(value: str | None) -> int | None:
    if not value:
        return None
    try:
        return int(value)
    except ValueError:
        return None


def send_json(handler, payload, status: int = 200) -> None:
    data = json.dumps(payload, ensure_ascii=False, default=str).encode("utf-8")
    handler.send_response(status)
    handler.send_header("Content-Type", "application/json; charset=utf-8")
    handler.send_header("Content-Length", str(len(data)))
    handler.send_header("Cache-Control", "no-store")
    handler.end_headers()
    handler.wfile.write(data)
