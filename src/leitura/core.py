"""Núcleo do ARA 535 — Leitura: biblioteca local, metas e ritmo.

Tudo determinístico e offline, só biblioteca padrão. Nenhum dado sai
da máquina: a biblioteca é um CSV seu, editável à mão.
"""
from __future__ import annotations

import csv
import html
import io
from collections import Counter
from dataclasses import dataclass, asdict

STATUS = ("lido", "lendo", "fila")

DEMO_CSV = """titulo;autor;genero;paginas;pagina_atual;status;nota;prioridade;resenha
Dom Casmurro;Machado de Assis;Romance;256;256;lido;5;3;sim
Memórias Póstumas de Brás Cubas;Machado de Assis;Romance;368;368;lido;5;3;sim
A Hora da Estrela;Clarice Lispector;Romance;88;88;lido;4;3;sim
Vidas Secas;Graciliano Ramos;Romance;176;176;lido;4;3;nao
Capitães da Areia;Jorge Amado;Romance;280;280;lido;5;3;sim
O Cortiço;Aluísio Azevedo;Romance;304;304;lido;3;3;nao
O Alienista;Machado de Assis;Novela;112;112;lido;4;3;sim
Grande Sertão: Veredas;João Guimarães Rosa;Romance;608;214;lendo;0;1;nao
Cem Anos de Solidão;Gabriel García Márquez;Romance;448;0;fila;0;1;nao
Ensaio sobre a Cegueira;José Saramago;Romance;312;0;fila;0;2;nao
Sagarana;João Guimarães Rosa;Contos;386;0;fila;0;2;nao
A Rosa do Povo;Carlos Drummond de Andrade;Poesia;272;0;fila;0;3;nao
"""


@dataclass
class Livro:
    titulo: str
    autor: str
    genero: str
    paginas: int
    pagina_atual: int
    status: str
    nota: int
    prioridade: int
    resenha: bool

    @property
    def progresso(self) -> float:
        if self.paginas <= 0:
            return 0.0
        return round(100.0 * min(self.pagina_atual, self.paginas) / self.paginas, 1)

    @property
    def restantes(self) -> int:
        return max(0, self.paginas - self.pagina_atual)


def carregar_csv(texto: str) -> list[Livro]:
    """Lê o CSV da biblioteca (separador ';', cabeçalho obrigatório)."""
    leitor = csv.DictReader(io.StringIO(texto.strip()), delimiter=";")
    obrigatorios = {"titulo", "autor", "genero", "paginas", "pagina_atual",
                    "status", "nota", "prioridade", "resenha"}
    if leitor.fieldnames is None or not obrigatorios.issubset(
            {c.strip() for c in leitor.fieldnames}):
        raise ValueError("cabeçalho esperado: " + ";".join(sorted(obrigatorios)))
    livros = []
    for i, linha in enumerate(leitor, start=2):
        try:
            livro = Livro(
                titulo=linha["titulo"].strip(),
                autor=linha["autor"].strip(),
                genero=linha["genero"].strip(),
                paginas=int(linha["paginas"]),
                pagina_atual=int(linha["pagina_atual"]),
                status=linha["status"].strip().lower(),
                nota=int(linha["nota"]),
                prioridade=int(linha["prioridade"]),
                resenha=linha["resenha"].strip().lower() in ("sim", "s", "true", "1"),
            )
        except (ValueError, AttributeError) as exc:
            raise ValueError(f"linha {i} inválida: {exc}") from exc
        if livro.status not in STATUS:
            raise ValueError(f"linha {i}: status '{livro.status}' fora de {STATUS}")
        if livro.paginas <= 0 or not 0 <= livro.pagina_atual <= livro.paginas:
            raise ValueError(f"linha {i}: páginas inconsistentes")
        if not 0 <= livro.nota <= 5:
            raise ValueError(f"linha {i}: nota fora de 0–5")
        livros.append(livro)
    if not livros:
        raise ValueError("biblioteca vazia")
    return livros


def estatisticas(livros: list[Livro]) -> dict:
    lidos = [l for l in livros if l.status == "lido"]
    lendo = [l for l in livros if l.status == "lendo"]
    fila = [l for l in livros if l.status == "fila"]
    notas = [l.nota for l in lidos if l.nota > 0]
    paginas_lidas = sum(l.pagina_atual for l in livros)
    paginas_restantes = sum(l.restantes for l in lendo + fila)
    generos = Counter(l.genero for l in livros)
    autores = Counter(l.autor for l in livros)
    proximo = None
    if fila:
        escolhido = sorted(fila, key=lambda l: (l.prioridade, l.titulo))[0]
        proximo = {"titulo": escolhido.titulo, "autor": escolhido.autor,
                   "paginas": escolhido.paginas, "prioridade": escolhido.prioridade}
    return {
        "total": len(livros),
        "lidos": len(lidos),
        "lendo": len(lendo),
        "na_fila": len(fila),
        "paginas_total": sum(l.paginas for l in livros),
        "paginas_lidas": paginas_lidas,
        "paginas_restantes": paginas_restantes,
        "nota_media": round(sum(notas) / len(notas), 2) if notas else 0.0,
        "resenhas": sum(1 for l in livros if l.resenha),
        "generos": dict(sorted(generos.items())),
        "autor_mais_presente": autores.most_common(1)[0][0] if autores else "",
        "livros_do_autor_mais_presente": autores.most_common(1)[0][1] if autores else 0,
        "proximo_da_fila": proximo,
        "em_andamento": [{"titulo": l.titulo, "progresso": l.progresso,
                          "pagina_atual": l.pagina_atual, "paginas": l.paginas}
                         for l in lendo],
    }


def meta(alvo: int, lidos: int, dias_restantes: int,
         paginas_restantes: int = 0) -> dict:
    """Ritmo necessário para fechar a meta anual de leitura."""
    if alvo <= 0 or dias_restantes <= 0 or lidos < 0 or paginas_restantes < 0:
        raise ValueError("alvo e dias devem ser positivos; lidos/páginas >= 0")
    faltam = max(0, alvo - lidos)
    return {
        "alvo": alvo,
        "lidos": lidos,
        "faltam_livros": faltam,
        "dias_restantes": dias_restantes,
        "progresso_pct": round(100.0 * min(lidos, alvo) / alvo, 1),
        "livros_por_mes": round(faltam / (dias_restantes / 30.0), 2),
        "dias_por_livro": round(dias_restantes / faltam, 1) if faltam else 0.0,
        "paginas_por_dia": round(paginas_restantes / dias_restantes, 2)
        if paginas_restantes else 0.0,
        "meta_cumprida": faltam == 0,
    }


def estimativa(paginas: int, paginas_por_hora: float = 30.0,
               minutos_por_dia: float = 30.0) -> dict:
    """Quanto tempo um livro leva no seu ritmo declarado."""
    if paginas <= 0 or paginas_por_hora <= 0 or minutos_por_dia <= 0:
        raise ValueError("páginas, ritmo e minutos devem ser positivos")
    horas = paginas / paginas_por_hora
    paginas_dia = paginas_por_hora * minutos_por_dia / 60.0
    return {
        "paginas": paginas,
        "paginas_por_hora": paginas_por_hora,
        "horas_totais": round(horas, 2),
        "paginas_por_dia": round(paginas_dia, 1),
        "dias": round(paginas / paginas_dia, 1),
    }


def livros_json(livros: list[Livro]) -> list[dict]:
    saida = []
    for l in livros:
        d = asdict(l)
        d["progresso"] = l.progresso
        d["restantes"] = l.restantes
        saida.append(d)
    return saida


def grafico_svg(livros: list[Livro] | None = None) -> str:
    """Gráfico determinístico (gerado pelo próprio código): páginas por status."""
    livros = livros or carregar_csv(DEMO_CSV)
    rotulos = [("Lidas", sum(l.pagina_atual for l in livros if l.status == "lido"), "#7a4a21"),
               ("Em andamento", sum(l.pagina_atual for l in livros if l.status == "lendo"), "#b5651d"),
               ("Restantes", sum(l.restantes for l in livros if l.status != "lido"), "#d9c39a")]
    maximo = max(v for _, v, _ in rotulos) or 1
    barras = []
    for i, (nome, valor, cor) in enumerate(rotulos):
        y = 70 + i * 62
        largura = round(520 * valor / maximo, 1)
        barras.append(
            f'<text x="30" y="{y + 22}" font-family="Georgia,serif" font-size="17" fill="#3a2a18">{html.escape(nome)}</text>'
            f'<rect x="190" y="{y}" width="{largura}" height="30" rx="3" fill="{cor}"/>'
            f'<text x="{200 + largura}" y="{y + 22}" font-family="Georgia,serif" font-size="17" fill="#3a2a18">{valor} pág.</text>')
    return ('<svg xmlns="http://www.w3.org/2000/svg" width="820" height="300" viewBox="0 0 820 300">'
            '<rect width="820" height="300" fill="#f6ecd9"/>'
            '<text x="30" y="40" font-family="Georgia,serif" font-size="24" fill="#3a2a18">'
            'ARA 535 — Páginas da estante (demo)</text>'
            + "".join(barras) + "</svg>\n")


def demo() -> dict:
    livros = carregar_csv(DEMO_CSV)
    est = estatisticas(livros)
    return {"estatisticas": est,
            "meta": meta(24, est["lidos"], 180, est["paginas_restantes"]),
            "estimativa_proximo": estimativa(est["proximo_da_fila"]["paginas"], 30, 30)}
