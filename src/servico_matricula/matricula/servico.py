"""Confirmação da matrícula."""

from servico_matricula.elegibilidade.contrato import VerificadorElegibilidade
from servico_matricula.matricula.contrato import (
    AlunoInelegivel,
    ComprovanteMatricula,
    MatriculaDuplicada,
    PedidoMatricula,
    TurmaInexistente,
    TurmaSemVagas,
)
from servico_matricula.matricula.repositorio import RepositorioMatriculas
from servico_matricula.oferta.contrato import ConsultaOferta


class ServicoMatricula:
    def __init__(
        self,
        oferta: ConsultaOferta,
        elegibilidade: VerificadorElegibilidade,
        repositorio: RepositorioMatriculas,
    ):
        self._oferta = oferta
        self._elegibilidade = elegibilidade
        self._repositorio = repositorio

    async def confirmar(self, pedido: PedidoMatricula) -> ComprovanteMatricula:
        turma = await self._oferta.obter_turma(pedido.codigo_turma)
        if turma is None:
            raise TurmaInexistente(f"Turma {pedido.codigo_turma} não encontrada")
        if self._repositorio.existe(pedido):
            raise MatriculaDuplicada("Aluno já matriculado nesta turma")

        resultado = await self._elegibilidade.verificar(
            pedido.matricula_aluno, turma.pre_requisitos
        )
        if not resultado.elegivel:
            raise AlunoInelegivel(resultado.motivo or "Aluno inelegível")

        # A verificação de duplicidade é repetida porque, durante a espera pela
        # elegibilidade, outro pedido do mesmo aluno pode ter sido confirmado.
        if self._repositorio.existe(pedido):
            raise MatriculaDuplicada("Aluno já matriculado nesta turma")
        if not await self._oferta.reservar_vaga(pedido.codigo_turma):
            raise TurmaSemVagas(f"Turma {pedido.codigo_turma} sem vagas")
        return self._repositorio.registrar(pedido)
