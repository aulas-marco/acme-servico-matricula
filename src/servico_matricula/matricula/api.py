"""Rotas HTTP do módulo de matrícula."""

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from servico_matricula.matricula.contrato import (
    AlunoInelegivel,
    MatriculaDuplicada,
    MatriculaRecusada,
    PedidoMatricula,
    TurmaInexistente,
    TurmaSemVagas,
)
from servico_matricula.matricula.servico import ServicoMatricula

CODIGO_HTTP_POR_RECUSA: dict[type[MatriculaRecusada], int] = {
    TurmaInexistente: 404,
    AlunoInelegivel: 422,
    TurmaSemVagas: 409,
    MatriculaDuplicada: 409,
}


class PedidoEntrada(BaseModel):
    matricula_aluno: str
    codigo_turma: str


def criar_rotas(servico: ServicoMatricula) -> APIRouter:
    rotas = APIRouter(prefix="/matriculas", tags=["matricula"])

    @rotas.post("", status_code=201)
    async def confirmar_matricula(entrada: PedidoEntrada) -> dict:
        pedido = PedidoMatricula(entrada.matricula_aluno, entrada.codigo_turma)
        try:
            comprovante = await servico.confirmar(pedido)
        except MatriculaRecusada as recusa:
            raise HTTPException(CODIGO_HTTP_POR_RECUSA[type(recusa)], recusa.motivo)
        return {
            "numero": comprovante.numero,
            "matricula_aluno": comprovante.matricula_aluno,
            "codigo_turma": comprovante.codigo_turma,
            "confirmada_em": comprovante.confirmada_em.isoformat(),
        }

    return rotas
