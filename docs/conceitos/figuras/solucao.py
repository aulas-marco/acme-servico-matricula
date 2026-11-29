"""Desenho da visão de contêineres da solução ACME, comum a todos os arquivos de docs/conceitos.

A função desenhar_conteineres() recebe, opcionalmente, a situação de cada contêiner no
recorte e a lista de elementos em destaque, e é usada tanto pela visão geral quanto pelos
recortes de cada etapa do projeto.
"""
import os

from lib import Figura, AMA, AMACL, AZ1, AZ2, AZCL, SUB

PASTA = os.path.dirname(os.path.abspath(__file__))


def salvar(f: Figura, nome: str) -> None:
    """Grava a figura em SVG na pasta docs/conceitos/figuras."""
    with open(os.path.join(PASTA, f"{nome}.svg"), "w", encoding="utf-8") as arq:
        arq.write(f.svg())

# Posição e conteúdo de cada contêiner: (x, y, w, h, ícone, título, subtítulo)
CONTEINERES = {
    "aluno": (60, 60, 380, 130, "pessoas", "Aluno", ["renova a matrícula"]),
    "canais": (610, 60, 380, 130, "tela", ["Portal e", "aplicativo"], []),
    "gateway": (1160, 60, 380, 130, "portao", "Gateway de APIs", ["ponto único de entrada"]),
    "servico": (960, 340, 560, 130, "engrenagem", "Serviço de matrícula", ["publica turmas, verifica e confirma"]),
    "acl": (1160, 650, 380, 130, "escudo", ["Camada", "anticorrupção"], []),
    "nucleo": (610, 650, 380, 130, "codigo", "Núcleo COBOL", ["sob o CICS, sem alteração"]),
    "banco": (60, 650, 380, 130, "banco", "Banco Oracle", ["dados do núcleo"]),
}


def desenhar_conteineres(f: Figura, situacao=None, destaque=("servico",)):
    """Desenha os sete contêineres, as setas entre eles e a fronteira do escopo da disciplina."""
    f.fronteira(900, 250, 680, 300, None)
    f.texto(924, 286, "Escopo da disciplina: componentes e código", "lab", cor=AZ2, tam=22)
    for chave, (x, y, w, h, icone, titulo, sub) in CONTEINERES.items():
        f.cartao(x, y, w, h, icone, titulo, sub, destaque=chave in destaque)
    # Setas do fluxo da requisição
    f.seta(442, 125, 606, 125, "a")
    f.seta(992, 125, 1156, 125, "a")
    f.seta(1490, 192, 1490, 336, "a")
    f.texto(1474, 318, "HTTPS, JSON", "r", "end")
    f.seta(1490, 472, 1490, 646, "a")
    f.texto(1474, 610, "situação do aluno", "r", "end")
    f.seta(1158, 715, 994, 715, "a")
    f.texto(1076, 700, "CICS", "r", "middle")
    f.seta(608, 715, 444, 715, "a")
    f.texto(526, 700, "SQL", "r", "middle")
    if situacao:
        for chave, rotulo in situacao.items():
            x, y, w, h = CONTEINERES[chave][:4]
            construido = rotulo.startswith("Construído")
            # Os contêineres da direita deixam livre a faixa da seta vertical
            largura = w - 84 - 80 if x + w > 1500 else w - 84 - 20
            f.etiqueta(x + 84, y + h + 10, largura, 40, rotulo, fundo=AMACL if construido else "#FFFFFF",
                       borda=AMA if construido else "#B8C2D3", bw=2, tam=19, cor=SUB)


def legenda(f: Figura, x, y, itens):
    """Legenda em lista: cada item é (cor da borda, cor do fundo, texto)."""
    for i, (borda, fundo, txt) in enumerate(itens):
        f.add(f'<rect x="{x}" y="{y + i * 46}" width="34" height="26" rx="6" fill="{fundo}" stroke="{borda}" stroke-width="3"/>')
        f.texto(x + 48, y + i * 46 + 20, txt, "s")


# Posição dos componentes do serviço de matrícula: (x, y, w, h, ícone, título, subtítulo)
COMPONENTES = {
    "raiz": (340, 80, 540, 120, "engrenagem", "Raiz de composição", ["principal.py"]),
    "matricula": (340, 320, 540, 140, "check", "Módulo de matrícula", ["matricula/", "confirma a inscrição"]),
    "oferta": (80, 670, 480, 140, "documento", "Módulo de oferta", ["oferta/", "turmas e vagas"]),
    "elegibilidade": (660, 670, 480, 140, "pessoas", "Módulo de elegibilidade", ["elegibilidade/", "situação e pré-requisitos"]),
}


def _proibido(f: Figura, d: str, cx: float, cy: float) -> None:
    f.caminho(d, "y", tracejada=True, larg=3.5)
    f.add(f'<g stroke="{AMA}" stroke-width="6" stroke-linecap="round"><line x1="{cx-16}" y1="{cy-16}" x2="{cx+16}" y2="{cy+16}"/>'
          f'<line x1="{cx+16}" y1="{cy-16}" x2="{cx-16}" y2="{cy+16}"/></g>')


def desenhar_componentes(f: Figura, destaque=(), subtitulos=None) -> None:
    """Desenha a visão de componentes: raiz de composição, três módulos, contratos públicos e regras de dependência."""
    subtitulos = subtitulos or {}
    f.fronteira(40, 20, 1140, 860, None)
    f.texto(64, 58, "Serviço de matrícula", "lab", cor=AZ2, tam=24)
    for chave, (x, y, w, h, icone, titulo, sub) in COMPONENTES.items():
        f.cartao(x, y, w, h, icone, titulo, subtitulos.get(chave, sub), destaque=chave in destaque)
    # Contratos públicos de oferta e de elegibilidade
    for x in (250, 830):
        f.etiqueta(x, 620, 160, 36, "contrato.py", fundo=AMACL, borda=AMA, bw=2, tam=19, cls="t", peso=700)
    # Externos ao contêiner
    f.cartao(1240, 90, 320, 110, "portao", "Gateway de APIs", [])
    f.cartao(1240, 670, 320, 140, "escudo", ["Camada", "anticorrupção"], [])
    f.seta(1238, 140, 884, 140, "a")
    f.texto(1060, 126, "HTTPS, JSON", "r", "middle")
    # Dependências permitidas
    f.seta(610, 202, 610, 316, "a")
    f.texto(626, 266, "cria os módulos e liga os contratos", "r")
    f.seta(500, 462, 340, 616, "a")
    f.texto(400, 520, "contrato de oferta", "r", "end")
    f.seta(720, 462, 900, 616, "a")
    f.texto(820, 520, "contrato de elegibilidade", "r")
    f.seta(1142, 740, 1236, 740, "a")
    # Dependências proibidas
    _proibido(f, "M562,760 H658", 610, 760)
    f.texto(610, 836, "oferta e elegibilidade", "r", "middle")
    f.texto(610, 862, "independentes entre si", "r", "middle")
    _proibido(f, "M338,400 H130 V666", 210, 400)
    f.texto(64, 300, "Matrícula não importa", "r")
    f.texto(64, 326, "a implementação de", "r")
    f.texto(64, 352, "outro módulo", "r")
