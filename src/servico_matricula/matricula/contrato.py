"""Contrato público do módulo de matrícula."""

from dataclasses import dataclass
from datetime import datetime


@dataclass(frozen=True)
class PedidoMatricula:
    matricula_aluno: str
    codigo_turma: str


@dataclass(frozen=True)
class ComprovanteMatricula:
    numero: int
    matricula_aluno: str
    codigo_turma: str
    confirmada_em: datetime


class MatriculaRecusada(Exception):
    """Pedido recusado por regra de negócio. O atributo `motivo` explica a recusa."""

    def __init__(self, motivo: str):
        super().__init__(motivo)
        self.motivo = motivo


class TurmaInexistente(MatriculaRecusada):
    pass


class AlunoInelegivel(MatriculaRecusada):
    pass


class TurmaSemVagas(MatriculaRecusada):
    pass


class MatriculaDuplicada(MatriculaRecusada):
    pass
