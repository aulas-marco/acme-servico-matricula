"""Figura da etapa 02-cenarios: o cenário de desempenho em seis partes sobre a solução."""
from lib import Figura, AMA, AMACL, AZ1, AZ2, AZCL, TEXTO
from solucao import desenhar_conteineres, salvar

PARTES = [
    ("Fonte do estímulo", "Alunos pelo portal e pelo aplicativo"),
    ("Estímulo", "5.800 sessões simultâneas"),
    ("Artefato", "Serviço e camada anticorrupção"),
    ("Ambiente", "Abertura, às 08h00, por 30 minutos"),
    ("Resposta", "Inscrição, vaga reservada e confirmação"),
    ("Medida da resposta", "Percentil 95 em até 4 segundos"),
]


def marcador(f, cx, cy, n):
    f.add(f'<circle cx="{cx}" cy="{cy}" r="19" fill="{AMA}"/>')
    f.texto(cx, cy + 8, str(n), "t", "middle", cor="#FFFFFF", tam=22)


f = Figura(
    "Cenário de desempenho sobre a solução ACME",
    "A visão de contêineres com o aluno, o serviço de matrícula e a camada anticorrupção em destaque e, à "
    "esquerda, as seis partes do cenário de desempenho: fonte do estímulo, estímulo de 5.800 sessões "
    "simultâneas, artefato, ambiente da abertura às 08h00 por 30 minutos, resposta e medida do percentil 95 "
    "em até 4 segundos. Os números 1, 2 e 3 marcam no diagrama a fonte, o estímulo e o artefato.",
)
desenhar_conteineres(f, destaque=("aluno", "servico", "acl"))
f.add(f'<rect x="50" y="230" width="810" height="380" rx="16" fill="#FFFFFF" stroke="#D9DEEA" stroke-width="2"/>')
f.texto(80, 272, "Cenário de desempenho na abertura da matrícula", "lab", cor=AZ1, tam=24)
for i, (parte, conteudo) in enumerate(PARTES):
    y = 300 + i * 50
    ultimo = i == len(PARTES) - 1
    if ultimo:
        f.add(f'<rect x="64" y="{y}" width="782" height="44" rx="10" fill="{AMACL}" stroke="{AMA}" stroke-width="2"/>')
    f.add(f'<circle cx="96" cy="{y + 22}" r="16" fill="{AZ2}"/>')
    f.texto(96, y + 29, str(i + 1), "t", "middle", cor="#FFFFFF", tam=19)
    f.texto(126, y + 30, parte, "t", tam=21)
    f.texto(360, y + 30, conteudo, "s", cor=TEXTO)
marcador(f, 440, 62, 1)
f.texto(524, 108, "5.800 sessões", "r", "middle")
marcador(f, 524, 160, 2)
marcador(f, 962, 342, 3)
marcador(f, 1540, 652, 3)
salvar(f, "02-cenarios-desempenho")
