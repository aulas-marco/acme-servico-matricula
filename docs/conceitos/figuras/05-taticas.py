"""Figura da etapa 05-taticas: as três táticas de desempenho na visão de componentes."""
from lib import Figura, AMA, AZ1
from solucao import desenhar_componentes, salvar

f = Figura(
    "Táticas de desempenho na visão de componentes",
    "A visão de componentes do serviço de matrícula com os módulos de matrícula e de oferta em destaque. "
    "O módulo de matrícula recebe a fila com 32 trabalhadores e 2.000 posições e a confirmação idempotente "
    "por chave. O módulo de oferta recebe o cache da descrição das turmas com validade de 60 segundos. À "
    "direita, o pico de 5.800 sessões chega pelo gateway, e no máximo 32 chamadas simultâneas seguem para "
    "a camada anticorrupção.",
)
desenhar_componentes(f, destaque=("matricula", "oferta"), subtitulos={
    "matricula": ["fila: 32 trabalhadores e 2.000 posições", "idempotência pela chave do pedido"],
    "oferta": ["cache da turma por 60 segundos", "vagas sempre lidas na origem"],
})
f.texto(1400, 250, "Pico na abertura", "t", "middle", tam=22)
f.texto(1400, 284, "5.800 sessões simultâneas", "s", "middle")
f.add(f'<rect x="1255" y="560" width="290" height="80" rx="12" fill="#FFF4CC" stroke="{AMA}" stroke-width="2"/>')
f.texto(1400, 592, "Até 32 chamadas", "t", "middle", tam=21)
f.texto(1400, 622, "simultâneas ao núcleo", "s", "middle")
salvar(f, "05-taticas-componentes")
