"""Application WSGI unique : toutes les routes /api/* sont servies ici."""
from __future__ import annotations

import json
from urllib.parse import parse_qs, urlparse

from api._db import (DETAIL_SQL, INGREDIENTS_SQL, LIST_SQL, STEPS_SQL,
                     as_int, first, rows)


def respond(start_response, payload, status: str = "200 OK"):
    body = json.dumps(payload, ensure_ascii=False, default=str).encode("utf-8")
    headers = [
        ("Content-Type", "application/json; charset=utf-8"),
        ("Content-Length", str(len(body))),
        ("Cache-Control", "no-store"),
    ]
    start_response(status, headers)
    return [body]


def application(environ, start_response):
    if environ.get("REQUEST_METHOD", "GET") != "GET":
        return respond(start_response, {"error": "methode non autorisee"}, "405 Method Not Allowed")

    path = urlparse(environ.get("PATH_INFO", "")).path.rstrip("/") or "/"
    query = parse_qs(environ.get("QUERY_STRING", ""))
    get = lambda key: (query.get(key) or [None])[0]

    try:
        if path == "/api/filters":
            return respond(start_response, {
                "saisons": rows("SELECT id_saison AS id, nom FROM saisons ORDER BY id_saison"),
                "categories": rows("SELECT id_categorie AS id, nom FROM categories ORDER BY nom"),
                "difficultes": rows("SELECT DISTINCT difficulte AS nom FROM recettes ORDER BY nom"),
                "ingredients": rows("SELECT id_ingredient AS id, nom FROM ingredients ORDER BY nom"),
                "tags": rows("SELECT id_tag AS id, nom FROM tags ORDER BY nom"),
            })

        if path == "/api/stats":
            stats = first("""
                SELECT (SELECT count(*) FROM recettes) AS recettes,
                       (SELECT count(*) FROM saisons) AS saisons,
                       (SELECT count(*) FROM ingredients) AS ingredients,
                       (SELECT count(*) FROM recette_etapes) AS etapes
            """)
            return respond(start_response, stats)

        if path == "/api/recipes":
            return respond(start_response, rows(LIST_SQL, {
                "saison": as_int(get("saison")),
                "difficulte": get("difficulte"),
                "ingredient": as_int(get("ingredient")),
                "tag": as_int(get("tag")),
                "max_time": as_int(get("max_time")),
                "q": get("q") or None,
            }))

        if path.startswith("/api/recipes/"):
            rid = as_int(path.rsplit("/", 1)[-1])
            if rid is None:
                return respond(start_response, {"error": "identifiant invalide"}, "400 Bad Request")
            recipe = first(DETAIL_SQL, (rid,))
            if recipe is None:
                return respond(start_response, {"error": "recette introuvable"}, "404 Not Found")
            recipe["ingredients"] = rows(INGREDIENTS_SQL, (rid,))
            recipe["etapes"] = rows(STEPS_SQL, (rid,))
            return respond(start_response, recipe)

        return respond(start_response, {"error": "route inconnue"}, "404 Not Found")
    except Exception as exc:
        return respond(start_response, {"error": str(exc)}, "500 Internal Server Error")
