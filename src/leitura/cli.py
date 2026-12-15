"""CLI do ARA 535 — Leitura."""
import argparse
import json
import sys
from pathlib import Path

from . import __version__
from .core import (DEMO_CSV, carregar_csv, demo, estatisticas, estimativa,
                   grafico_svg, meta)
from .server import PORTA, serve


def _imprime_demo() -> None:
    d = demo()
    e, m, est = d["estatisticas"], d["meta"], d["estimativa_proximo"]
    print("ARA 535 — Leitura (demo offline, biblioteca de exemplo)")
    print(f"Estante: {e['total']} livros · {e['lidos']} lidos · "
          f"{e['lendo']} lendo · {e['na_fila']} na fila")
    print(f"Páginas: {e['paginas_lidas']} lidas de {e['paginas_total']} "
          f"({e['paginas_restantes']} restantes)")
    print(f"Nota média: {e['nota_media']} · resenhas: {e['resenhas']} · "
          f"autor mais presente: {e['autor_mais_presente']} "
          f"({e['livros_do_autor_mais_presente']} livros)")
    andamento = e["em_andamento"][0]
    print(f"Lendo agora: {andamento['titulo']} — página "
          f"{andamento['pagina_atual']}/{andamento['paginas']} "
          f"({andamento['progresso']}%)")
    print(f"Próximo da fila: {e['proximo_da_fila']['titulo']} "
          f"({e['proximo_da_fila']['paginas']} pág.) — a 30 pág./h, "
          f"30 min/dia: {est['horas_totais']} h em {est['dias']} dias")
    print(f"Meta: {m['lidos']}/{m['alvo']} livros ({m['progresso_pct']}%) — "
          f"faltam {m['faltam_livros']} em {m['dias_restantes']} dias: "
          f"{m['livros_por_mes']} livros/mês, {m['paginas_por_dia']} pág./dia")


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(
        prog="ara535", description="ARA 535 — Leitura: biblioteca, metas e resenhas locais.")
    parser.add_argument("--version", action="version",
                        version=f"ara535 {__version__}")
    sub = parser.add_subparsers(dest="comando")
    sub.add_parser("demo", help="demonstração determinística offline")
    p_an = sub.add_parser("analisar", help="estatísticas de um CSV de biblioteca")
    p_an.add_argument("arquivo")
    p_meta = sub.add_parser("meta", help="ritmo para fechar a meta anual")
    p_meta.add_argument("--alvo", type=int, default=24)
    p_meta.add_argument("--lidos", type=int, default=7)
    p_meta.add_argument("--dias", type=int, default=180)
    p_meta.add_argument("--paginas-restantes", type=int, default=0)
    p_est = sub.add_parser("estimativa", help="tempo para terminar um livro")
    p_est.add_argument("--paginas", type=int, required=True)
    p_est.add_argument("--paginas-por-hora", type=float, default=30.0)
    p_est.add_argument("--minutos-por-dia", type=float, default=30.0)
    p_graf = sub.add_parser("grafico", help="gera o grafico.svg (próprio código)")
    p_graf.add_argument("arquivo", nargs="?", default="assets/grafico.svg")
    p_serve = sub.add_parser("serve", help=f"interface web em 127.0.0.1:{PORTA}")
    p_serve.add_argument("--porta", type=int, default=PORTA)
    args = parser.parse_args(argv)

    try:
        if args.comando in (None, "demo"):
            _imprime_demo()
        elif args.comando == "analisar":
            livros = carregar_csv(Path(args.arquivo).read_text(encoding="utf-8"))
            print(json.dumps(estatisticas(livros), ensure_ascii=False, indent=2))
        elif args.comando == "meta":
            print(json.dumps(meta(args.alvo, args.lidos, args.dias,
                                  args.paginas_restantes),
                             ensure_ascii=False, indent=2))
        elif args.comando == "estimativa":
            print(json.dumps(estimativa(args.paginas, args.paginas_por_hora,
                                        args.minutos_por_dia),
                             ensure_ascii=False, indent=2))
        elif args.comando == "grafico":
            destino = Path(args.arquivo)
            destino.parent.mkdir(parents=True, exist_ok=True)
            destino.write_text(grafico_svg(), encoding="utf-8")
            print(f"gráfico escrito em {destino}")
        elif args.comando == "serve":
            serve(args.porta)
    except (ValueError, OSError) as exc:
        print(f"erro: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
