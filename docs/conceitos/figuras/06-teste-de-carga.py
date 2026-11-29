"""Figura da etapa 06-teste-de-carga: o teste de carga do pico como função de adequação."""
from lib import Figura, AMA, AMACL, AZ1, AZ2, AZCL
from solucao import salvar

f = Figura(
    "Teste de carga do pico como função de adequação",
    "No alto, o gerador de carga com 5.800 sessões simultâneas chama o serviço de matrícula, que roda num "
    "único processo e consulta a camada anticorrupção simulada com 50 milissegundos de latência. Embaixo, a "
    "função de adequação em três etapas: a métrica, com o percentil 95 da confirmação e a taxa de falhas, os "
    "limites de 4.000 milissegundos e de 0,1%, e o resultado pelo código de saída, 0 para aprovado, 1 para "
    "reprovado e 2 para teste não executado.",
)
f.cartao(40, 70, 440, 170, "pessoas", "Gerador de carga", ["5.800 sessões simultâneas", "100 novas por segundo, 10 min"])
f.cartao(580, 70, 440, 170, "engrenagem", "Serviço de matrícula", ["um único processo", "porta livre e rota de saúde"], destaque=True)
f.cartao(1120, 70, 440, 170, "escudo", ["Camada", "anticorrupção"], ["simulada, 50 ms por chamada"])
f.seta(482, 155, 576, 155, "a")
f.seta(1022, 155, 1116, 155, "a")
f.texto(529, 138, "HTTP", "r", "middle")
f.fronteira(40, 330, 1520, 520, "Função de adequação, avaliada ao fim da execução", cor=AZ1, tracejada=False)
ETAPAS = [
    ("Métrica", ["Percentil 95 do tempo", "de confirmação", "Taxa de falhas"]),
    ("Limite", ["4.000 milissegundos", "0,1% de falhas"]),
    ("Resultado", ["Código 0: aprovado", "Código 1: reprovado", "Código 2: não executou"]),
]
for i, (titulo, linhas) in enumerate(ETAPAS):
    x = 90 + i * 490
    f.add(f'<rect x="{x}" y="410" width="420" height="300" rx="16" fill="{AZCL}" stroke="{AZ2}" stroke-width="2.5"/>')
    f.texto(x + 210, 460, titulo, "t", "middle", cor=AZ1, tam=28)
    f.linhas(x + 210, 580, linhas, "s", passo=36, tam=24)
    if i < 2:
        f.seta(x + 424, 560, x + 486, 560, "a", larg=4)
f.add(f'<rect x="90" y="740" width="1400" height="80" rx="12" fill="{AMACL}" stroke="{AMA}" stroke-width="2"/>')
f.texto(790, 790, "Sem o limite de falhas, respostas de erro rápidas aprovariam a meta de tempo", "t", "middle", tam=24)
f.caminho("M800,242 V326", "a", tracejada=True)
f.texto(816, 296, "estatísticas da execução", "r")
salvar(f, "06-teste-de-carga-funcao")
