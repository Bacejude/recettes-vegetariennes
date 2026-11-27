from http.server import BaseHTTPRequestHandler

from _db import first, send_json


class handler(BaseHTTPRequestHandler):  # noqa: N801

    def do_GET(self):  # noqa: N802
        try:
            send_json(self, first("""
                SELECT (SELECT count(*) FROM recettes) AS recettes,
                       (SELECT count(*) FROM saisons) AS saisons,
                       (SELECT count(*) FROM ingredients) AS ingredients,
                       (SELECT count(*) FROM recette_etapes) AS etapes
            """))
        except Exception as exc:
            send_json(self, {"error": str(exc)}, 500)

    def log_message(self, *args):
        pass
