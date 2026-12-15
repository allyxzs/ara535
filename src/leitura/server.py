"""Servidor local do ARA 535 (só 127.0.0.1, só stdlib)."""
import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

from . import __version__
from .core import DEMO_CSV, carregar_csv, estatisticas, livros_json, meta, estimativa
from .web import pagina

PORTA = 5350


def make_server(porta: int = PORTA) -> ThreadingHTTPServer:
    class Handler(BaseHTTPRequestHandler):
        def log_message(self, *args):  # silêncio
            pass

        def _envia(self, codigo, corpo, tipo="application/json; charset=utf-8"):
            dados = corpo.encode("utf-8") if isinstance(corpo, str) else corpo
            self.send_response(codigo)
            self.send_header("Content-Type", tipo)
            self.send_header("Content-Length", str(len(dados)))
            self.end_headers()
            self.wfile.write(dados)

        def _json(self, codigo, obj):
            self._envia(codigo, json.dumps(obj, ensure_ascii=False))

        def do_GET(self):
            livros = carregar_csv(DEMO_CSV)
            if self.path == "/":
                self._envia(200, pagina(), "text/html; charset=utf-8")
            elif self.path == "/api/health":
                self._json(200, {"ok": True, "agente": "ara535",
                                 "nome": "Leitura", "versao": __version__,
                                 "porta": PORTA})
            elif self.path == "/api/biblioteca":
                self._json(200, {"livros": livros_json(livros),
                                 "estatisticas": estatisticas(livros)})
            else:
                self._json(404, {"erro": "rota não encontrada"})

        def do_POST(self):
            try:
                tamanho = int(self.headers.get("Content-Length") or 0)
                corpo = json.loads(self.rfile.read(tamanho) or b"{}")
                if self.path == "/api/meta":
                    self._json(200, meta(int(corpo["alvo"]), int(corpo["lidos"]),
                                         int(corpo["dias"]),
                                         int(corpo.get("paginas_restantes", 0))))
                elif self.path == "/api/estimativa":
                    self._json(200, estimativa(
                        int(corpo["paginas"]),
                        float(corpo.get("paginas_por_hora", 30)),
                        float(corpo.get("minutos_por_dia", 30))))
                else:
                    self._json(404, {"erro": "rota não encontrada"})
            except (ValueError, KeyError, TypeError) as exc:
                self._json(400, {"erro": str(exc)})

    return ThreadingHTTPServer(("127.0.0.1", porta), Handler)


def serve(porta: int = PORTA) -> None:
    servidor = make_server(porta)
    print(f"ARA 535 — Leitura em http://127.0.0.1:{porta} (Ctrl+C para parar)")
    try:
        servidor.serve_forever()
    except KeyboardInterrupt:
        pass
