"""Figuras da etapa 03-modulos: o contêiner aberto em módulos e a visão de componentes."""
from lib import Figura, AZ2, AZCL, AMA
from solucao import desenhar_componentes, desenhar_conteineres, salvar

f = Figura(
    "Do contêiner aos componentes",
    "A visão de contêineres com o serviço de matrícula em destaque e, à esquerda, o mesmo serviço aberto "
    "em três módulos, oferta, elegibilidade e matrícula, que formam o nível de componentes.",
)
desenhar_conteineres(f)
f.fronteira(60, 240, 780, 360, "Nível de componentes", cor=AZ2, tracejada=False)
for i, nome in enumerate(("Oferta", "Elegibilidade", "Matrícula")):
    f.etiqueta(90 + i * 250, 330, 220, 90, nome, cls="t", fundo=AZCL, tam=24)
f.etiqueta(90, 470, 720, 90, ["Um único processo, com um contrato", "público publicado por módulo"], fundo="#FFFFFF", tam=22)
f.caminho("M958,360 L842,300", "a", tracejada=True, larg=3)
f.caminho("M958,450 L842,540", "a", tracejada=True, larg=3)
salvar(f, "03-modulos-recorte")

f = Figura(
    "Visão de componentes do serviço de matrícula",
    "Dentro da fronteira do serviço de matrícula, a raiz de composição cria os módulos e liga os contratos. "
    "O módulo de matrícula depende só dos contratos públicos de oferta e de elegibilidade. Oferta e "
    "elegibilidade são independentes entre si, e a matrícula não importa a implementação de outro módulo, "
    "duas regras marcadas com tracejado e X. A elegibilidade chama a camada anticorrupção, fora do serviço, "
    "e o gateway de APIs chama a raiz de composição.",
)
desenhar_componentes(f)
salvar(f, "componentes-servico")
