"""Figura da etapa 04-adr: o estilo escolhido e as opções descartadas no registro de decisão."""
from lib import Figura, AMA, AMACL, AZ1, AZ2, AZCL, SUB
from solucao import salvar

f = Figura(
    "Estilo interno do serviço de matrícula: opção escolhida e opções descartadas",
    "Quatro colunas. A primeira, em destaque, é o monolito modular escolhido: uma unidade implantável com os "
    "módulos de oferta, elegibilidade e matrícula. As outras três são as opções descartadas no registro de "
    "decisão: monolito em camadas técnicas, três microsserviços e a confirmação separada em serviço próprio, "
    "cada uma com o motivo do descarte.",
)
W, G, X0 = 360, 30, 35


def caixa(x, y, w, h, txt, tam=20, fundo=AZCL, borda=AZ2):
    f.etiqueta(x, y, w, h, txt, cls="t", fundo=fundo, borda=borda, tam=tam, bw=2)


def unidade(x, y, w, h):
    f.add(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="14" fill="#FFFFFF" stroke="{AZ1}" stroke-width="3"/>')


def rede(x1, y1, x2, y2):
    f.caminho(f"M{x1},{y1} L{x2},{y2}", "y", tracejada=True, larg=3)


COLUNAS = [
    ("Monolito modular", True, ["Chamadas entre módulos no", "mesmo processo e fronteiras", "verificadas a cada alteração"]),
    ("Camadas técnicas", False, ["Regras dos três módulos", "misturadas na camada de", "negócio, sem verificação"]),
    ("Três microsserviços", False, ["Duas chamadas de rede a", "mais dentro dos 4 segundos", "e três unidades para operar"]),
    ("Confirmação separada", False, ["Chamada de rede à", "elegibilidade no caminho", "crítico da confirmação"]),
]
f.texto(800, 70, "Estilo interno do serviço de matrícula", "h", "middle", tam=34)
for i, (titulo, escolhida, motivo) in enumerate(COLUNAS):
    x = X0 + i * (W + G)
    borda, bw = (AMA, 4) if escolhida else ("#D9DEEA", 2)
    f.add(f'<rect x="{x}" y="110" width="{W}" height="760" rx="16" fill="#FFFFFF" stroke="{borda}" stroke-width="{bw}"/>')
    f.texto(x + W / 2, 160, titulo, "t", "middle", tam=26)
    cx = x + 40
    if i == 0:
        unidade(cx, 200, 280, 320)
        for k, m in enumerate(("Oferta", "Elegibilidade", "Matrícula")):
            caixa(cx + 20, 225 + k * 95, 240, 70, m)
    elif i == 1:
        unidade(cx, 200, 280, 320)
        for k, m in enumerate(("Apresentação", "Negócio", "Dados")):
            caixa(cx + 20, 225 + k * 95, 240, 70, m)
    elif i == 2:
        for k, (m, yy, xx) in enumerate((("Matrícula", 200, cx + 50), ("Oferta", 420, cx - 10), ("Elegibilidade", 420, cx + 150))):
            unidade(xx, yy, 140 if k else 180, 100)
            caixa(xx + 10, yy + 15, (120 if k else 160), 70, m, tam=17)
        rede(cx + 100, 302, cx + 60, 416)
        rede(cx + 180, 302, cx + 220, 416)
        f.texto(x + W / 2, 380, "rede", "r", "middle")
    else:
        unidade(cx + 50, 200, 180, 100)
        caixa(cx + 60, 215, 160, 70, "Matrícula", tam=18)
        unidade(cx, 400, 280, 120)
        caixa(cx + 10, 425, 125, 70, "Oferta", tam=17)
        caixa(cx + 145, 425, 125, 70, "Elegibilidade", tam=15)
        rede(cx + 160, 302, cx + 200, 396)
        f.texto(cx + 196, 360, "rede", "r")
    rotulo = "Escolhida" if escolhida else "Descartada"
    f.etiqueta(x + 90, 570, 180, 44, rotulo, fundo=AMACL if escolhida else "#FFFFFF",
               borda=AMA if escolhida else "#B8C2D3", bw=2, tam=21, cls="t")
    f.linhas(x + W / 2, 720, motivo, "s", passo=32)
salvar(f, "04-adr-opcoes")
