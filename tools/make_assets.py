#!/usr/bin/env python3
"""Gera assets/print.png e assets/demo.gif (820x460): o estojo de lápis
aberto com um lápis por categoria da demo; o GIF aponta os lápis um a um
(comprimento = nota)."""
from PIL import Image, ImageDraw, ImageFont
import os

RAIZ = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
W, H = 820, 460


def fonte(tam, negrito=False):
    nomes = ["/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf" if negrito
             else "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf",
             "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"]
    for n in nomes:
        if os.path.exists(n):
            return ImageFont.truetype(n, tam)
    return ImageFont.load_default()


# (categoria, nota, cor) — dados reais da demo
LAPIS = [
    ("identidade", 65, (230, 57, 70)),
    ("comandos", 12, (244, 162, 97)),
    ("ativação", 60, (42, 157, 143)),
    ("configuração", 72, (67, 97, 238)),
    ("pacote", 69, (155, 93, 229)),
]


def cena(quadro=11):
    img = Image.new("RGB", (W, H), (247, 234, 217))
    d = ImageDraw.Draw(img)
    d.text((410, 42), "ARA 794 · Extensões de Editor", font=fonte(30, True),
           fill=(58, 44, 30), anchor="mm")
    d.text((410, 76), "estudio-exemplo.lapis-magico — nota 56/100 · 8 erros · 8 avisos",
           font=fonte(15), fill=(138, 115, 88), anchor="mm")
    # estojo aberto
    d.rounded_rectangle([50, 104, 770, 388], radius=28, fill=(181, 84, 30))
    d.rounded_rectangle([68, 122, 752, 370], radius=20, fill=(138, 63, 20))
    for x in range(92, 740, 26):  # costura do zíper
        d.line([x, 136, x + 14, 136], fill=(217, 142, 74), width=4)
    for i, (cat, nota, cor) in enumerate(LAPIS):
        y = 162 + i * 42
        fracao = min(1.0, max(0.0, (quadro - i * 1.8) / 3))
        comp = round((70 + nota * 4.4) * fracao)
        d.text((196, y + 11), cat, font=fonte(14, True), fill=(247, 234, 217), anchor="rm")
        if comp > 0:
            d.rectangle([212, y, 212 + comp, y + 22], fill=cor)
            d.rectangle([212, y, 228, y + 22], fill=(232, 162, 180))  # borracha
            d.polygon([(212 + comp, y), (246 + comp, y + 11), (212 + comp, y + 22)],
                      fill=(243, 217, 176))
            d.polygon([(234 + comp, y + 5), (246 + comp, y + 11), (234 + comp, y + 17)],
                      fill=(51, 51, 51))
            d.text((262 + comp, y + 11), str(nota), font=fonte(16, True),
                   fill=(247, 234, 217), anchor="lm")
    d.text((410, 424), "veredito: não empacote ainda — corrija os erros (127.0.0.1:7940)",
           font=fonte(14), fill=(138, 115, 88), anchor="mm")
    return img


def main():
    os.makedirs(os.path.join(RAIZ, "assets"), exist_ok=True)
    cena().save(os.path.join(RAIZ, "assets", "print.png"))
    quadros = [cena(q) for q in range(12)]
    quadros[0].save(os.path.join(RAIZ, "assets", "demo.gif"), save_all=True,
                    append_images=quadros[1:], duration=200, loop=0)
    print("print.png e demo.gif gerados")


if __name__ == "__main__":
    main()
