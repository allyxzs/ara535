# ARA 535 — Leitura

![Demonstração do Leitura](assets/demo.gif)

<img src="assets/logo.svg" width="96" align="left" alt="Logo do ARA 535">

**Sua estante, suas metas, suas resenhas — sem sair da sua máquina.**

O Leitura é o agente de domínio de leitura da família ARA: organiza a sua
biblioteca (lidos, lendo, fila), acompanha o progresso página a página,
calcula o ritmo para fechar a meta anual, estima quanto tempo cada livro
leva no seu ritmo e guarda notas e resenhas. Tudo local e privado: a
biblioteca é um CSV seu, editável à mão, e nada é enviado para nuvem,
conta ou serviço externo. Sem fingir IA nem integração com lojas ou
redes de leitura — é organização e conta de verdade, com a biblioteca
padrão do Python.

![Interface do Leitura](assets/print.png)

## O que ele faz

- **Biblioteca** em CSV (`titulo;autor;genero;paginas;pagina_atual;status;nota;prioridade;resenha`),
  com validação linha a linha (status, páginas e nota consistentes).
- **Estatísticas reais**: livros por status, páginas lidas/restantes, nota
  média, resenhas escritas, gêneros, autor mais presente e o próximo da
  fila por prioridade.
- **Meta anual**: quantos livros faltam, livros por mês, dias por livro e
  páginas por dia para fechar no prazo.
- **Estimativa de tempo**: horas totais e dias para terminar um livro no
  seu ritmo (páginas/hora e minutos/dia declarados por você).

## Exemplos reais (demo offline, valores conferidos)

A demo usa a biblioteca de exemplo (12 clássicos, em
`exemplo/biblioteca.csv`) e roda sem rede:

- Estante: **12 livros · 7 lidos · 1 lendo · 4 na fila**
- Páginas: **1798 lidas** de 3610 (**1812 restantes**)
- Nota média **4,29** · **5 resenhas** · autor mais presente:
  **Machado de Assis (3 livros)**
- Lendo agora: *Grande Sertão: Veredas*, página **214/608 (35,2%)**
- Próximo da fila: *Cem Anos de Solidão* (448 pág.) — a 30 pág./h e
  30 min/dia, **14,93 h em 29,9 dias**
- Meta de 24 livros: **7/24 (29,2%)**, faltam **17 em 180 dias** →
  **2,83 livros/mês** e **10,07 pág./dia**

![Gráfico da estante de demonstração](assets/grafico.svg)

## Como rodar

Só Python 3.10+ da biblioteca padrão — nenhuma dependência.

```bash
./bin/ara535 demo                                   # demonstração offline
./bin/ara535 analisar exemplo/biblioteca.csv        # estatísticas do seu CSV
./bin/ara535 meta --alvo 24 --lidos 7 --dias 180 --paginas-restantes 1812
./bin/ara535 estimativa --paginas 448 --paginas-por-hora 30 --minutos-por-dia 30
./bin/ara535 grafico assets/grafico.svg             # gráfico do próprio código
./bin/ara535 serve                                  # http://127.0.0.1:5350
```

## Interface web

Em `http://127.0.0.1:5350` (só localhost) fica a **estante de madeira com
lombadas**: cada livro é uma lombada colorida com título e autor, o livro
em leitura traz o marcador vermelho, e clicar numa lombada puxa o livro e
abre a ficha (status, progresso, nota em estrelas, resenha). Ao lado, a
calculadora de meta chama a API local e devolve o ritmo necessário.

## API JSON

| Rota | O que faz |
|---|---|
| `GET /api/health` | saúde do agente |
| `GET /api/biblioteca` | livros + estatísticas da biblioteca de exemplo |
| `POST /api/meta` | `{alvo, lidos, dias, paginas_restantes}` → ritmo da meta |
| `POST /api/estimativa` | `{paginas, paginas_por_hora, minutos_por_dia}` → tempo de leitura |

## Testes

```bash
make test    # unittest: núcleo, demo determinística, gráfico e servidor
make check   # testes + gráfico byte a byte
```

## Privacidade

Local e privado por desenho: servidor só em `127.0.0.1:5350`, sem rede
externa, sem CDN, sem telemetria. Seus livros, notas e resenhas ficam no
seu CSV.

## Licença

MIT — veja [LICENSE](LICENSE). Copyright (c) 2026 allyxzs.
