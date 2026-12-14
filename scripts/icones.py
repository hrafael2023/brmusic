#!/usr/bin/env python3
"""Ícones do Music BR em preto e branco (mesmo padrão do brstamps e do brfilms).

O desenho é o disco do logo: sulcos, losango no centro e o selo com o furo.
- assets/icone.svg: logo do cabeçalho (disco preto #111, losango branco);
- assets/favicon.svg: ícone da aba; no modo escuro do navegador fica invertido (disco branco);
- assets/icones/*.png (app instalável): fundo #111 de ponta a ponta e o disco branco no centro.
  icone-192/512: o disco ocupa 78% do lado (propósito "any");
  icone-maskable-192/512: 60%, dentro da zona segura de 80% do Android;
  apple-touch-icon (180): 70%.

  python3 scripts/icones.py
"""
from pathlib import Path
from PIL import Image, ImageDraw

RAIZ = Path(__file__).resolve().parent.parent
PASTA = RAIZ / "assets" / "icones"
PRETO, BRANCO = "#111111", "#ffffff"
SULCO_CLARO, SULCO_ESCURO = "#4a4a4a", "#b5b5b5"  # sulcos sobre o disco preto / sobre o disco branco


def svg(disco, sulco, losango, selo, furo, classes=False):
    """Disco no viewBox 64x64 (mesmas medidas do logo colorido)."""
    c = (lambda n: f' class="{n}"') if classes else (lambda n: "")
    f = (lambda cor: "") if classes else (lambda cor: f' fill="{cor}"')
    s = (lambda cor: "") if classes else (lambda cor: f' stroke="{cor}"')
    return (f'<circle cx="32" cy="32" r="31"{c("disco")}{f(disco)}/>'
            f'<circle cx="32" cy="32" r="22" fill="none"{c("sulco")}{s(sulco)} stroke-width="2"/>'
            f'<circle cx="32" cy="32" r="15" fill="none"{c("sulco")}{s(sulco)} stroke-width="2"/>'
            f'<path d="M32 6 58 32 32 58 6 32z"{c("losango")}{f(losango)}/>'
            f'<circle cx="32" cy="32" r="11"{c("selo")}{f(selo)}/>'
            f'<circle cx="32" cy="32" r="2.5"{c("furo")}{f(furo)}/>')


def gravar_svgs():
    cab = '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64">'
    (RAIZ / "assets" / "icone.svg").write_text(cab + svg(PRETO, SULCO_CLARO, BRANCO, PRETO, BRANCO) + "</svg>\n")
    estilo = ("<style>.disco,.selo{fill:#111}.losango,.furo{fill:#fff}.sulco{stroke:#4a4a4a}"
              "@media(prefers-color-scheme:dark){.disco,.selo{fill:#fff}.losango,.furo{fill:#111}.sulco{stroke:#b5b5b5}}</style>")
    (RAIZ / "assets" / "favicon.svg").write_text(cab + estilo + svg(None, None, None, None, None, classes=True) + "</svg>\n")


def icone(lado, fracao):
    """Fundo preto; disco branco com sulcos cinza, losango preto, selo branco e furo preto."""
    S = 4  # supersampling
    L = lado * S
    im = Image.new("RGB", (L, L), PRETO)
    d = ImageDraw.Draw(im)
    esc = fracao * L / 62  # o disco (raio 31) ocupa "fracao" do lado
    cx = cy = L / 2
    P = lambda x, y: (cx + (x - 32) * esc, cy + (y - 32) * esc)
    circ = lambda r, **kw: d.ellipse([cx - r * esc, cy - r * esc, cx + r * esc, cy + r * esc], **kw)
    circ(31, fill=BRANCO)
    for r in (22, 15):
        circ(r, outline=SULCO_ESCURO, width=max(1, round(2 * esc)))
    d.polygon([P(32, 6), P(58, 32), P(32, 58), P(6, 32)], fill=PRETO)
    circ(11, fill=BRANCO)
    circ(2.5, fill=PRETO)
    return im.resize((lado, lado), Image.LANCZOS)


def main():
    gravar_svgs()
    PASTA.mkdir(parents=True, exist_ok=True)
    for lado in (192, 512):
        icone(lado, .78).save(PASTA / f"icone-{lado}.png", optimize=True)
        icone(lado, .60).save(PASTA / f"icone-maskable-{lado}.png", optimize=True)
    icone(180, .70).save(PASTA / "apple-touch-icon.png", optimize=True)
    print("ícones gerados: assets/icone.svg, assets/favicon.svg e", PASTA.relative_to(RAIZ))


if __name__ == "__main__":
    main()
