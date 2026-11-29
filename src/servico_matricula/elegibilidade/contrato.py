"""Contrato público do módulo de elegibilidade."""

from dataclasses import dataclass
from typing import Protocol


@dataclass(frozen=True)
class ResultadoElegibilidade:
    elegivel: bool
    motivo: str | None = None


class VerificadorElegibilidade(Protocol):
    async def verificar(
        self, matricula_aluno: str, pre_requisitos: tuple[str, ...]
    ) -> ResultadoElegibilidade:
        """Verifica a situação do aluno e os pré-requisitos da disciplina."""
        ...
