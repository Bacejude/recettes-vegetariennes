from http.server import BaseHTTPRequestHandler
from urllib.parse import parse_qs, urlparse

from _db import LIST_SQL, as_int, rows, send_json


class handler(BaseHTTPRequestHandler):  # noqa: N801

    def do_GET(self):  # noqa: N802
        try:
            query = parse_qs(urlparse(self.path).query)
            get = lambda key: (query.get(key) or [None])[0]
            send_json(self, rows(LIST_SQL, {
                "saison": as_int(get("saison")),
                "difficulte": get("difficulte"),
                "ingredient": as_int(get("ingredient")),
                "tag": as_int(get("tag")),
                "max_time": as_int(get("max_time")),
                "q": get("q") or None,
            }))
        except Exception as exc:
            send_json(self, {"error": str(exc)}, 500)

    def log_message(self, *args):
        pass
