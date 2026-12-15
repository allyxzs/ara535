"""UI-objeto do ARA 535: estante de madeira com lombadas e marcador."""
import html
import json

from .core import DEMO_CSV, carregar_csv, livros_json, estatisticas

CORES = ["#7a2e2e", "#274156", "#3d5a3a", "#8a5a19", "#5b3a6e", "#94452a",
         "#20555a", "#6e2f4f", "#42502a", "#7a4a21", "#2e4a7a", "#8c2f39"]

CSS = """
*{box-sizing:border-box}body{margin:0;background:#241a12;color:#f0e2c8;
font-family:Georgia,'Times New Roman',serif}
.parede{max-width:980px;margin:0 auto;padding:26px 18px 42px}
h1{font-size:32px;margin:0;letter-spacing:.5px}
.sub{color:#c9b18a;margin:6px 0 20px;font-style:italic}
.estante{background:linear-gradient(180deg,#4a2f1a,#3a2413);border:10px solid #2c1a0c;
border-radius:6px;padding:18px 22px 6px;box-shadow:0 18px 40px rgba(0,0,0,.55),
inset 0 0 60px rgba(0,0,0,.45)}
.prateleira{display:flex;align-items:flex-end;gap:5px;min-height:248px;
border-bottom:16px solid #5a3a1e;box-shadow:0 10px 14px rgba(0,0,0,.5);
padding:0 8px;margin-bottom:22px}
.lombada{position:relative;border:0;border-radius:3px 3px 0 0;cursor:pointer;
color:#f3e5c3;font-family:inherit;padding:10px 2px;overflow:hidden;
box-shadow:inset 3px 0 5px rgba(255,255,255,.18),inset -4px 0 6px rgba(0,0,0,.45);
transition:transform .18s}
.lombada:hover,.lombada.ativa{transform:translateY(-14px)}
.lombada span{display:block;writing-mode:vertical-rl;font-size:13px;
letter-spacing:1px;max-height:78%;overflow:hidden;margin:0 auto}
.lombada em{display:block;writing-mode:vertical-rl;font-size:10px;opacity:.8;margin:6px auto 0}
.lombada::before,.lombada::after{content:"";position:absolute;left:4px;right:4px;
height:2px;background:rgba(240,210,140,.75)}
.lombada::before{top:8px}.lombada::after{bottom:8px}
.marcador{position:absolute;top:-2px;left:50%;width:9px;height:64px;background:#c0392b;
transform:translateX(-50%);clip-path:polygon(0 0,100% 0,100% 100%,50% 82%,0 100%)}
.abaixo{display:grid;grid-template-columns:1fr 1fr;gap:18px;margin-top:22px}
@media(max-width:720px){.abaixo{grid-template-columns:1fr}}
.ficha{background:#f6ecd9;color:#3a2a18;border-radius:4px;padding:18px 20px;
box-shadow:0 10px 24px rgba(0,0,0,.45);transform:rotate(-.4deg)}
.ficha h2{margin:0 0 4px;font-size:21px}.ficha p{margin:5px 0;line-height:1.45}
.barra{height:12px;background:#e0cda6;border-radius:6px;overflow:hidden}
.barra i{display:block;height:100%;background:#7a4a21}
label{display:block;font-size:14px;margin:10px 0 3px}
input{width:100%;padding:8px;border:1px solid #b99b68;border-radius:4px;
background:#fffaf0;font-family:inherit;font-size:15px}
button.acao{margin-top:12px;background:#7a2e2e;color:#f6ecd9;border:0;
padding:10px 18px;border-radius:4px;font-family:inherit;font-size:15px;cursor:pointer}
.placar{display:flex;gap:22px;flex-wrap:wrap;margin:14px 2px 0;color:#e6d3ab}
.placar b{font-size:22px;color:#fff3d6}
.rodape{color:#a98f66;font-size:13px;margin-top:20px;font-style:italic}
"""


def pagina() -> str:
    livros = carregar_csv(DEMO_CSV)
    dados = json.dumps(livros_json(livros), ensure_ascii=False)
    est = estatisticas(livros)
    lombadas = []
    for i, l in enumerate(livros):
        altura = 168 + (l.paginas % 72)
        largura = 40 + (l.paginas % 26)
        marcador = '<i class="marcador"></i>' if l.status == "lendo" else ""
        lombadas.append(
            '<button class="lombada" data-i="%d" title="%s" '
            'style="background:%s;height:%dpx;width:%dpx">%s<span>%s</span>'
            '<em>%s</em></button>' % (
                i, html.escape(l.titulo), CORES[i % len(CORES)], altura,
                largura, marcador, html.escape(l.titulo),
                html.escape(l.autor.split()[-1])))
    js = """
const livros=__DADOS__;
const ficha=document.getElementById('ficha');
function mostrar(i){
 document.querySelectorAll('.lombada').forEach(b=>b.classList.toggle('ativa',+b.dataset.i===i));
 const l=livros[i];
 const nota=l.nota?('★'.repeat(l.nota)+'☆'.repeat(5-l.nota)):'sem nota ainda';
 ficha.innerHTML='<h2>'+l.titulo+'</h2><p><i>'+l.autor+'</i> · '+l.genero+'</p>'
 +'<p>Status: <b>'+l.status+'</b> · '+l.pagina_atual+' de '+l.paginas+' páginas ('+l.progresso+'%)</p>'
 +'<div class="barra"><i style="width:'+l.progresso+'%"></i></div>'
 +'<p>'+nota+(l.resenha?' · resenha escrita ✎':'')+'</p>'
 +(l.status==='fila'?'<p>Prioridade na fila: '+l.prioridade+'</p>':'');
}
document.querySelectorAll('.lombada').forEach(b=>b.onclick=()=>mostrar(+b.dataset.i));
mostrar(7);
document.getElementById('calc').onclick=async()=>{
 const corpo={alvo:+document.getElementById('alvo').value,
  lidos:+document.getElementById('lidos').value,
  dias:+document.getElementById('dias').value,
  paginas_restantes:+document.getElementById('restantes').value};
 const r=await fetch('/api/meta',{method:'POST',headers:{'Content-Type':'application/json'},
  body:JSON.stringify(corpo)});
 const d=await r.json();
 document.getElementById('resultado').textContent=r.ok?
  ('Faltam '+d.faltam_livros+' livros: '+d.livros_por_mes+' por mês, um a cada '
   +d.dias_por_livro+' dias, '+d.paginas_por_dia+' páginas por dia.'):
  ('Erro: '+d.erro);
};
""".replace("__DADOS__", dados)
    return (
        '<!DOCTYPE html><html lang="pt-BR"><head><meta charset="utf-8">'
        '<meta name="viewport" content="width=device-width,initial-scale=1">'
        '<title>ARA 535 — Leitura</title><style>' + CSS + '</style></head><body>'
        '<div class="parede"><h1>📚 ARA 535 — Leitura</h1>'
        '<p class="sub">Sua estante, suas metas, suas resenhas — tudo nesta máquina, '
        'sem conta e sem nuvem. Clique numa lombada para tirar o livro da prateleira.</p>'
        '<div class="estante">'
        '<div class="prateleira">' + "".join(lombadas[:6]) + '</div>'
        '<div class="prateleira">' + "".join(lombadas[6:]) + '</div>'
        '</div>'
        '<div class="placar">'
        f'<span><b>{est["lidos"]}</b> lidos</span>'
        f'<span><b>{est["paginas_lidas"]}</b> páginas lidas</span>'
        f'<span><b>{est["nota_media"]}</b> nota média</span>'
        f'<span><b>{est["resenhas"]}</b> resenhas</span>'
        f'<span>próximo da fila: <b>{html.escape(est["proximo_da_fila"]["titulo"])}</b></span>'
        '</div>'
        '<div class="abaixo">'
        '<div class="ficha" id="ficha"></div>'
        '<div class="ficha"><h2>Meta de leitura</h2>'
        '<label>Alvo do ano (livros)<input id="alvo" type="number" value="24"></label>'
        '<label>Já lidos<input id="lidos" type="number" value="7"></label>'
        '<label>Dias restantes<input id="dias" type="number" value="180"></label>'
        '<label>Páginas restantes na estante<input id="restantes" type="number" value="'
        + str(est["paginas_restantes"]) + '"></label>'
        '<button class="acao" id="calc">Calcular ritmo</button>'
        '<p id="resultado"></p></div></div>'
        '<p class="rodape">Biblioteca de demonstração local e editável '
        '(exemplo/biblioteca.csv). Nenhum dado sai de 127.0.0.1.</p>'
        '</div><script>' + js + '</script></body></html>')
