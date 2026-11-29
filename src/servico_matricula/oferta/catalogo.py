"""Catálogo de turmas ofertadas, mantido em memória.

Na solução ACME o catálogo é lido de uma cópia de leitura alimentada pelo
núcleo acadêmico. Aqui a leitura é simulada com uma latência configurável.
"""

import asyncio

from servico_matricula.oferta.contrato import TurmaOfertada

DISCIPLINAS = (
    ("ALG1", "Algoritmos e Estruturas de Dados I", ()),
    ("ALG2", "Algoritmos e Estruturas de Dados II", ("ALG1",)),
    ("BD1", "Banco de Dados I", ("ALG1",)),
    ("ES1", "Engenharia de Software I", ()),
    ("ARQ1", "Arquitetura de Software", ("ES1", "ALG2")),
    ("RED1", "Redes de Computadores", ()),
    ("SO1", "Sistemas Operacionais", ("ALG2",)),
    ("CAL1", "Cálculo I", ()),
    ("EST1", "Estatística", ("CAL1",)),
    ("IA1", "Inteligência Artificial", ("EST1", "ALG2")),
)


def gerar_turmas(turmas_por_disciplina: int = 20, vagas_por_turma: int = 60) -> list[TurmaOfertada]:
    """Gera um catálogo determinístico de turmas para testes e demonstração."""
    return [
        TurmaOfertada(
            codigo=f"{codigo}-T{numero:02d}",
            codigo_disciplina=codigo,
            nome_disciplina=nome,
            vagas_totais=vagas_por_turma,
            pre_requisitos=pre_requisitos,
        )
        for codigo, nome, pre_requisitos in DISCIPLINAS
        for numero in range(1, turmas_por_disciplina + 1)
    ]


class CatalogoOferta:
    """Implementação em memória do contrato `ConsultaOferta`."""

    def __init__(self, turmas: list[TurmaOfertada], latencia_leitura_s: float = 0.0):
        self._turmas = {turma.codigo: turma for turma in turmas}
        self._vagas_ocupadas = {turma.codigo: 0 for turma in turmas}
        self._latencia_leitura_s = latencia_leitura_s

    async def _simular_leitura(self) -> None:
        if self._latencia_leitura_s:
            await asyncio.sleep(self._latencia_leitura_s)

    async def listar_turmas(self) -> list[TurmaOfertada]:
        await self._simular_leitura()
        return list(self._turmas.values())

    async def obter_turma(self, codigo: str) -> TurmaOfertada | None:
        await self._simular_leitura()
        return self._turmas.get(codigo)

    async def vagas_disponiveis(self, codigo: str) -> int:
        turma = self._turmas[codigo]
        return turma.vagas_totais - self._vagas_ocupadas[codigo]

    async def reservar_vaga(self, codigo: str) -> bool:
        # Sem await entre a leitura e a escrita: no laço de eventos do asyncio
        # nenhuma outra corrotina executa no meio, e a reserva é atômica.
        if self._vagas_ocupadas[codigo] >= self._turmas[codigo].vagas_totais:
            return False
        self._vagas_ocupadas[codigo] += 1
        return True
