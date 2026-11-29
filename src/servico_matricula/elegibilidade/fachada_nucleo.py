"""Acesso ao núcleo acadêmico pela fachada da camada anticorrupção.

Na solução ACME, a camada anticorrupção fica entre os serviços novos e o
núcleo COBOL. A fachada oferece operações simples, o tradutor converte os
conceitos do modelo novo para os do núcleo, e o adaptador chama a transação
CICS já existente. Este projeto não se conecta ao núcleo: a classe
`FachadaNucleoSimulada` respeita o mesmo contrato e devolve dados gerados em
memória, com uma latência configurável que representa a ida ao núcleo.
"""

import asyncio
from dataclasses import dataclass
from typing import Protocol

TOTAL_ALUNOS_ATIVOS = 38_400


@dataclass(frozen=True)
class SituacaoAcademica:
    """Situação do aluno já traduzida para o modelo do serviço de matrícula."""

    matricula_aluno: str
    ativo: bool
    pendencia_financeira: bool
    disciplinas_cursadas: frozenset[str]


class FachadaNucleoAcademico(Protocol):
    async def consultar_situacao(self, matricula_aluno: str) -> SituacaoAcademica | None: ...


def gerar_situacao(numero: int) -> SituacaoAcademica:
    """Gera a situação simulada de um aluno de forma determinística.

    Um em cada 50 alunos tem pendência financeira, um em cada 97 está inativo,
    e os alunos de número par já cursaram as disciplinas de base.
    """
    cursadas = {"ALG1", "ES1", "CAL1"}
    if numero % 2 == 0:
        cursadas |= {"ALG2", "EST1"}
    return SituacaoAcademica(
        matricula_aluno=f"{numero:06d}",
        ativo=numero % 97 != 0,
        pendencia_financeira=numero % 50 == 0,
        disciplinas_cursadas=frozenset(cursadas),
    )


class FachadaNucleoSimulada:
    """Substituto da fachada real, com os alunos de 000001 a 038400."""

    def __init__(self, latencia_s: float = 0.0, total_alunos: int = TOTAL_ALUNOS_ATIVOS):
        self._latencia_s = latencia_s
        self._total_alunos = total_alunos

    async def consultar_situacao(self, matricula_aluno: str) -> SituacaoAcademica | None:
        if self._latencia_s:
            await asyncio.sleep(self._latencia_s)
        if not matricula_aluno.isdigit():
            return None
        numero = int(matricula_aluno)
        if not 1 <= numero <= self._total_alunos:
            return None
        return gerar_situacao(numero)
