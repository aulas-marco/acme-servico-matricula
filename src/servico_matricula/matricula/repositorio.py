"""Registro das matrículas confirmadas, mantido em memória."""

from datetime import datetime, timezone

from servico_matricula.matricula.contrato import ComprovanteMatricula, PedidoMatricula


class RepositorioMatriculas:
    def __init__(self) -> None:
        self._por_aluno_turma: dict[tuple[str, str], ComprovanteMatricula] = {}

    def existe(self, pedido: PedidoMatricula) -> bool:
        return (pedido.matricula_aluno, pedido.codigo_turma) in self._por_aluno_turma

    def registrar(self, pedido: PedidoMatricula) -> ComprovanteMatricula:
        comprovante = ComprovanteMatricula(
            numero=len(self._por_aluno_turma) + 1,
            matricula_aluno=pedido.matricula_aluno,
            codigo_turma=pedido.codigo_turma,
            confirmada_em=datetime.now(timezone.utc),
        )
        self._por_aluno_turma[(pedido.matricula_aluno, pedido.codigo_turma)] = comprovante
        return comprovante

    def total(self) -> int:
        return len(self._por_aluno_turma)
