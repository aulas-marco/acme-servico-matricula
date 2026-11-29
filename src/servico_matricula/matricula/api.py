"""Rotas HTTP do módulo de matrícula."""

from fastapi import APIRouter, Header, HTTPException
from pydantic import BaseModel

from servico_matricula.elegibilidade.contrato import NucleoIndisponivel
from servico_matricula.matricula.contrato import (
    AlunoInelegivel,
    MatriculaDuplicada,
    MatriculaRecusada,
    PedidoMatricula,
    TurmaInexistente,
    TurmaSemVagas,
)
from servico_matricula.matricula.fila import FilaCheia, FilaConfirmacao
from servico_matricula.matricula.idempotencia import ChaveReutilizada, RegistroIdempotencia

CODIGO_HTTP_POR_RECUSA: dict[type[MatriculaRecusada], int] = {
    TurmaInexistente: 404,
    AlunoInelegivel: 422,
    TurmaSemVagas: 409,
    MatriculaDuplicada: 409,
}


class PedidoEntrada(BaseModel):
    matricula_aluno: str
    codigo_turma: str


def criar_rotas(fila: FilaConfirmacao, idempotencia: RegistroIdempotencia) -> APIRouter:
    rotas = APIRouter(prefix="/matriculas", tags=["matricula"])

    @rotas.post("", status_code=201)
    async def confirmar_matricula(
        entrada: PedidoEntrada,
        chave_idempotencia: str | None = Header(default=None, alias="Idempotency-Key"),
    ) -> dict:
        pedido = PedidoMatricula(entrada.matricula_aluno, entrada.codigo_turma)
        try:
            if chave_idempotencia:
                comprovante = await idempotencia.executar(chave_idempotencia, pedido, fila.submeter)
            else:
                comprovante = await fila.submeter(pedido)
        except MatriculaRecusada as recusa:
            raise HTTPException(CODIGO_HTTP_POR_RECUSA[type(recusa)], recusa.motivo)
        except ChaveReutilizada as erro:
            raise HTTPException(422, str(erro))
        except NucleoIndisponivel:
            raise HTTPException(
                503,
                "Núcleo acadêmico indisponível no momento. Repita o pedido com a mesma chave.",
                headers={"Retry-After": "5"},
            )
        except FilaCheia:
            raise HTTPException(
                503,
                "Muitos pedidos neste momento. Repita o pedido com a mesma chave.",
                headers={"Retry-After": "1"},
            )
        return {
            "numero": comprovante.numero,
            "matricula_aluno": comprovante.matricula_aluno,
            "codigo_turma": comprovante.codigo_turma,
            "confirmada_em": comprovante.confirmada_em.isoformat(),
        }

    return rotas
