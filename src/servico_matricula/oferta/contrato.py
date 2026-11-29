"""Contrato público do módulo de oferta.

Este é o único arquivo do módulo que outros módulos podem importar. A regra
é verificada pelos contratos de dependência do `pyproject.toml`.
"""

from dataclasses import dataclass
from typing import Protocol


@dataclass(frozen=True)
class TurmaOfertada:
    """Turma aberta para inscrição no período de matrícula."""

    codigo: str
    codigo_disciplina: str
    nome_disciplina: str
    vagas_totais: int
    pre_requisitos: tuple[str, ...] = ()


class ConsultaOferta(Protocol):
    """Operações que o módulo de oferta oferece aos demais módulos."""

    async def listar_turmas(self) -> list[TurmaOfertada]: ...

    async def obter_turma(self, codigo: str) -> TurmaOfertada | None: ...

    async def vagas_disponiveis(self, codigo: str) -> int: ...

    async def reservar_vaga(self, codigo: str) -> bool:
        """Reserva uma vaga e devolve False quando a turma está lotada."""
        ...
