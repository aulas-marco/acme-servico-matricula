"""Figura da etapa 01-contexto: recorte do projeto prático na solução ACME."""
from lib import Figura, AMA
from solucao import desenhar_conteineres, salvar

f = Figura(
    "Recorte do projeto prático na solução ACME",
    "Os mesmos contêineres da solução, com a situação de cada um no repositório: o serviço de matrícula "
    "é construído, o portal e o aplicativo são representados pelos testes, a camada anticorrupção é um "
    "adaptador simulado, os dados do núcleo ficam em memória, e o gateway e o banco ficam fora do recorte. "
    "Uma seta tracejada do serviço ao banco Oracle marca o acesso direto proibido por contrato de dependência.",
)
desenhar_conteineres(f, situacao={
    "aluno": "Fora do recorte",
    "canais": "Representados pelos testes",
    "gateway": "Fora do recorte",
    "servico": "Construído no repositório",
    "acl": "Adaptador simulado",
    "nucleo": "Dados em memória",
    "banco": "Fora do recorte",
})
# Acesso direto proibido: serviço -> banco, por fora da camada anticorrupção
f.caminho("M958,440 H250 V646", "y", tracejada=True, larg=4)
f.add(f'<g stroke="{AMA}" stroke-width="7" stroke-linecap="round"><line x1="580" y1="418" x2="624" y2="462"/>'
      f'<line x1="624" y1="418" x2="580" y2="462"/></g>')
f.texto(602, 400, "Acesso direto proibido por contrato de dependência", "t", "middle", tam=22)
salvar(f, "01-contexto-recorte")
