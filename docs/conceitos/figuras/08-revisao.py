"""Figura da etapa 08-revisao: achados da revisão de ponta a ponta sobre a visão de componentes."""
from lib import Figura, AMA, AMACL, SUB, TEXTO
from solucao import desenhar_componentes, salvar

# Resultado da execução completa do teste de carga, preenchido a partir do relatório da execução
CARGA = ("Teste de carga completo", ["5.800 sessões por 10 minutos", "Percentil 95: 6.500 ms", "Meta: até 4.000 ms", "Falhas: 55,55%, código 503", "Limite: 0,1%", "Reprovado"])

f = Figura(
    "Achados da revisão de ponta a ponta",
    "A visão de componentes do serviço de matrícula com o módulo de elegibilidade em destaque, porque a "
    "revisão acrescentou o tempo limite de 2 segundos na chamada ao núcleo. O módulo de matrícula traz a "
    "pendência do registro de idempotência sem limite, e a raiz de composição traz a limitação do estado em "
    "memória, que impede mais de uma instância. À direita, o resultado do teste de carga com 5.800 sessões por 10 minutos: percentil 95 de 6.500 milissegundos contra a meta de 4.000 e 55,55% de falhas com código 503 contra o limite de 0,1%, com a função de adequação reprovada.",
)
desenhar_componentes(f, destaque=("elegibilidade",), subtitulos={
    "raiz": ["estado em memória: uma instância"],
    "matricula": ["idempotência sem limite de memória", "pendente"],
    "elegibilidade": ["tempo limite de 2 s no núcleo", "corrigido na revisão"],
})
f.add(f'<rect x="1225" y="250" width="350" height="330" rx="14" fill="{AMACL}" stroke="{AMA}" stroke-width="2"/>')
f.linhas(1400, 300, [CARGA[0]], "t", tam=22)
f.linhas(1400, 450, CARGA[1] if isinstance(CARGA[1], list) else [CARGA[1]], "s", passo=30, cor=TEXTO)
salvar(f, "08-revisao-achados")
