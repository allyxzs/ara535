"""Gera assets/print.png e assets/demo.gif (820x460) com PIL.

Cena: a estante de lombadas da UI, com o marcador vermelho deslizando
e um livro sendo puxado da prateleira no GIF.
"""
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

RAIZ = Path(__file__).resolve().parents[1]
LARG, ALT = 820, 460
CORES = [(122, 46, 46), (39, 65, 86), (61, 90, 58), (138, 90, 25),
         (91, 58, 110), (148, 69, 42), (32, 85, 90), (110, 47, 79),
         (66, 80, 42), (122, 74, 33), (46, 74, 122), (140, 47, 57)]
TITULOS = ["Dom Casmurro", "Brás Cubas", "Hora da Estrela", "Vidas Secas",
           "Capitães da Areia", "O Cortiço", "O Alienista", "Grande Sertão",
           "Cem Anos", "Ensaio Cegueira", "Sagarana", "Rosa do Povo"]


def fonte(tamanho, negrito=False):
    nomes = ["/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf" if negrito
             else "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf",
             "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"]
    for nome in nomes:
        try:
            return ImageFont.truetype(nome, tamanho)
        except OSError:
            continue
    return ImageFont.load_default()


def cena(puxado=7, elevacao=0, marcador_x=None):
    img = Image.new("RGB", (LARG, ALT), (36, 26, 18))
    d = ImageDraw.Draw(img)
    d.text((36, 22), "ARA 535 — Leitura", font=fonte(30, True), fill=(240, 226, 200))
    d.text((36, 60), "7 lidos · 1798 páginas · nota média 4,29 · próximo: Cem Anos de Solidão",
           font=fonte(16), fill=(201, 177, 138))
    # moldura da estante
    d.rectangle([30, 96, 790, 424], fill=(58, 36, 19), outline=(44, 26, 12), width=8)
    for prateleira in range(2):
        base = 252 + prateleira * 158
        x = 52
        for j in range(6):
            i = prateleira * 6 + j
            largura = 46 + (i * 13) % 30
            altura = 118 + (i * 17) % 34
            sobe = elevacao if i == puxado else 0
            topo = base - altura - sobe
            d.rectangle([x, topo, x + largura, base - sobe], fill=CORES[i],
                        outline=(20, 12, 6), width=2)
            d.line([x + 5, topo + 10, x + largura - 5, topo + 10], fill=(240, 210, 140), width=2)
            d.line([x + 5, base - sobe - 10, x + largura - 5, base - sobe - 10],
                    fill=(240, 210, 140), width=2)
            # título na lombada (vertical)
            rot = Image.new("RGBA", (altura - 26, 20), (0, 0, 0, 0))
            rd = ImageDraw.Draw(rot)
            rd.text((2, 2), TITULOS[i], font=fonte(13), fill=(243, 229, 195, 255))
            rot = rot.rotate(90, expand=True)
            img.paste(rot, (x + largura // 2 - 10, topo + 14), rot)
            if i == 7:  # marcador no livro em leitura
                mx = marcador_x if marcador_x is not None else x + largura // 2
                d.polygon([(mx - 5, topo - 4), (mx + 5, topo - 4), (mx + 5, topo + 58),
                           (mx, topo + 48), (mx - 5, topo + 58)], fill=(192, 57, 43))
            x += largura + 9
        d.rectangle([42, base, 778, base + 14], fill=(90, 58, 30))
    return img


def main():
    assets = RAIZ / "assets"
    assets.mkdir(exist_ok=True)
    cena(elevacao=16).save(assets / "print.png")
    quadros = []
    for passo in range(12):
        elevacao = int(20 * abs(passo - 5.5) / 5.5) if passo else 0
        elevacao = 20 - elevacao
        quadros.append(cena(elevacao=max(0, elevacao)))
    quadros[0].save(assets / "demo.gif", save_all=True,
                    append_images=quadros[1:], duration=140, loop=0)
    print("assets gerados: print.png, demo.gif (12 quadros)")


if __name__ == "__main__":
    main()
