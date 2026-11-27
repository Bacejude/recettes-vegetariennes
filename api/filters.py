from http.server import BaseHTTPRequestHandler

from _db import rows, send_json


class handler(BaseHTTPRequestHandler):  # noqa: N801

    def do_GET(self):  # noqa: N802
        try:
            send_json(self, {
                "saisons": rows("SELECT id_saison AS id, nom FROM saisons ORDER BY id_saison"),
                "categories": rows("SELECT id_categorie AS id, nom FROM categories ORDER BY nom"),
                "difficultes": rows("SELECT DISTINCT difficulte AS nom FROM recettes ORDER BY nom"),
                "ingredients": rows("SELECT id_ingredient AS id, nom FROM ingredients ORDER BY nom"),
                "tags": rows("SELECT id_tag AS id, nom FROM tags ORDER BY nom"),
            })
        except Exception as exc:
            send_json(self, {"error": str(exc)}, 500)

    def log_message(self, *args):
        pass
