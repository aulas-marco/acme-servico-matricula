"""Figura da etapa 07-esteira: as funções de adequação na esteira de integração contínua."""
from lib import Figura, AMA, AMACL, AZ1, AZ2, AZCL
from solucao import salvar

f = Figura(
    "Funções de adequação na esteira de integração contínua",
    "Uma alteração do código, por envio à main ou por pull request, aciona a esteira. O primeiro trabalho "
    "executa os testes automatizados e os contratos de dependência entre módulos. O segundo trabalho só "
    "começa se o primeiro passar, executa o teste de carga reduzido com 50 sessões por 15 segundos e guarda "
    "as estatísticas como artefato mesmo quando reprova. O código de saída de cada passo decide a aprovação.",
)
f.cartao(40, 330, 300, 200, "codigo", ["Alteração", "do código"], ["envio à main", "ou pull request"])


def trabalho(x, titulo, passos, nota):
    f.fronteira(x, 120, 470, 620, None, cor=AZ1, tracejada=False)
    f.texto(x + 235, 170, titulo[0], "t", "middle", cor=AZ1, tam=26)
    f.texto(x + 235, 204, titulo[1], "t", "middle", cor=AZ1, tam=26)
    for i, p in enumerate(passos):
        y = 250 + i * 110
        f.etiqueta(x + 35, y, 400, 84, p, cls="t", fundo=AZCL, tam=22, peso=400)
        if i < len(passos) - 1:
            f.seta(x + 235, y + 86, x + 235, y + 108, "a")
    f.add(f'<rect x="{x + 35}" y="{250 + len(passos) * 110 + 10}" width="400" height="84" rx="12" fill="{AMACL}" stroke="{AMA}" stroke-width="2"/>')
    f.linhas(x + 235, 250 + len(passos) * 110 + 52, nota, "s", passo=28)


trabalho(410, ("Primeiro trabalho", "testes e fronteiras"),
         ["Instala o projeto", "Testes automatizados", "Contratos de dependência"],
         ["Reprova na primeira falha"])
trabalho(1000, ("Segundo trabalho", "carga reduzida"),
         ["Instala o projeto", ["Teste de carga curto,", "50 sessões por 15 s"], ["Guarda as estatísticas", "mesmo na reprovação"]],
         ["Percentil 95 até 4 s e", "falhas até 0,1%"])
f.seta(342, 430, 406, 430, "a", larg=4)
f.seta(882, 430, 996, 430, "a", larg=4)
for k, palavra in enumerate(("só se o", "primeiro", "passar")):
    f.texto(941, 358 + k * 24, palavra, "r", "middle")
f.add(f'<rect x="410" y="780" width="1060" height="80" rx="12" fill="#FFFFFF" stroke="#B8C2D3" stroke-width="2"/>')
f.texto(940, 830, "O teste de carga reduzido detecta regressões grosseiras e não prova as 5.800 sessões", "s", "middle", tam=22)
salvar(f, "07-esteira-trabalhos")
