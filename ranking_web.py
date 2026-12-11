import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from redis_client import META_KEY, RANKING_KEY, display_name, get_client

BASE_DIR = Path(__file__).resolve().parent
HTML_FILE = BASE_DIR / "ranking.html"
HOST = "127.0.0.1"
PORT = 8000

redis_client = get_client()


def build_ranking_payload(limit: int = 15) -> dict:
    top = redis_client.zrevrange(RANKING_KEY, 0, limit - 1, withscores=True)
    last_event = redis_client.hget(META_KEY, "last_event") or "Sin eventos aún"

    players = []
    for idx, (player_tag, score) in enumerate(top, start=1):
        score_num = int(score) if float(score).is_integer() else float(score)
        players.append(
            {
                "position": idx,
                "name": display_name(player_tag),
                "tag": player_tag,
                "score": score_num,
            }
        )

    return {
        "last_event": last_event,
        "players": players,
    }


class RankingHandler(BaseHTTPRequestHandler):
    def do_GET(self) -> None:
        if self.path in ("/", "/index.html", "/ranking.html"):
            content = HTML_FILE.read_bytes()
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(content)))
            self.end_headers()
            self.wfile.write(content)
        elif self.path == "/api/ranking":
            try:
                payload = json.dumps(build_ranking_payload()).encode("utf-8")
                self.send_response(200)
                self.send_header("Content-Type", "application/json; charset=utf-8")
                self.send_header("Content-Length", str(len(payload)))
                self.end_headers()
                self.wfile.write(payload)
            except Exception as exc:
                err = json.dumps({"error": str(exc)}).encode("utf-8")
                self.send_response(500)
                self.send_header("Content-Type", "application/json; charset=utf-8")
                self.send_header("Content-Length", str(len(err)))
                self.end_headers()
                self.wfile.write(err)
        else:
            self.send_response(404)
            self.end_headers()

    def log_message(self, format: str, *args) -> None:
        # Evita llenar la consola con cada petición /api/ranking
        return


def main() -> None:
    redis_client.ping()
    server = ThreadingHTTPServer((HOST, PORT), RankingHandler)
    print(f"Ranking web disponible en http://{HOST}:{PORT} (Ctrl + C para salir)")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nCerrando servidor web...")
    finally:
        server.server_close()
        redis_client.close()


if __name__ == "__main__":
    main()