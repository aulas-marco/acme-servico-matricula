"""Rotas HTTP do módulo de oferta."""

from fastapi import APIRouter, HTTPException

from servico_matricula.oferta.contrato import ConsultaOferta


def criar_rotas(oferta: ConsultaOferta) -> APIRouter:
    rotas = APIRouter(prefix="/ofertas", tags=["oferta"])

    @rotas.get("")
    async def listar_turmas() -> list[dict]:
        turmas = await oferta.listar_turmas()
        return [{"codigo": t.codigo, "disciplina": t.nome_disciplina} for t in turmas]

    @rotas.get("/{codigo}")
    async def obter_turma(codigo: str) -> dict:
        turma = await oferta.obter_turma(codigo)
        if turma is None:
            raise HTTPException(status_code=404, detail="Turma não encontrada")
        return {
            "codigo": turma.codigo,
            "disciplina": turma.nome_disciplina,
            "pre_requisitos": list(turma.pre_requisitos),
            "vagas_disponiveis": await oferta.vagas_disponiveis(codigo),
        }

    return rotas
