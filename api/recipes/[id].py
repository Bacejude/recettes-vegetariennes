from http.server import BaseHTTPRequestHandler
from urllib.parse import urlparse

from _db import (DETAIL_SQL, INGREDIENTS_SQL, STEPS_SQL,
                 as_int, first, rows, send_json)


class handler(BaseHTTPRequestHandler):  # noqa: N801

    def do_GET(self):  # noqa: N802
        try:
            rid = as_int(urlparse(self.path).path.rstrip("/").rsplit("/", 1)[-1])
            if rid is None:
                send_json(self, {"error": "identifiant invalide"}, 400)
                return
            recipe = first(DETAIL_SQL, (rid,))
            if recipe is None:
                send_json(self, {"error": "recette introuvable"}, 404)
                return
            recipe["ingredients"] = rows(INGREDIENTS_SQL, (rid,))
            recipe["etapes"] = rows(STEPS_SQL, (rid,))
            send_json(self, recipe)
        except Exception as exc:
            send_json(self, {"error": str(exc)}, 500)

    def log_message(self, *args):
        pass
