import argparse

from .app import make_server
from .store import LinkStore


def main():
    p = argparse.ArgumentParser(description="Run the URL shortener API")
    p.add_argument("--host", default="127.0.0.1")
    p.add_argument("--port", type=int, default=8000)
    p.add_argument("--db", default="links.db")
    a = p.parse_args()
    server = make_server(LinkStore(a.db), a.host, a.port)
    print(f"Listening on http://{a.host}:{a.port}")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    main()
