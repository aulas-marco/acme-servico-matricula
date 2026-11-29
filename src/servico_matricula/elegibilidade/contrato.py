"""Contrato público do módulo de elegibilidade."""

from dataclasses import dataclass
from typing import Protocol


@dataclass(frozen=True)
class ResultadoElegibilidade:
    elegivel: bool
    motivo: str | None = None


class NucleoIndisponivel(Exception):
    """O núcleo acadêmico não respondeu dentro do tempo limite."""


class VerificadorElegibilidade(Protocol):
    async def verificar(
        self, matricula_aluno: str, pre_requisitos: tuple[str, ...]
    ) -> ResultadoElegibilidade:
        """Verifica a situação do aluno e os pré-requisitos da disciplina.

        Levanta `NucleoIndisponivel` quando o núcleo não responde a tempo.
        """
        ...
