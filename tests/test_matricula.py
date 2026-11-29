import asyncio

import pytest

from servico_matricula.elegibilidade.fachada_nucleo import FachadaNucleoSimulada
from servico_matricula.elegibilidade.verificador import ServicoElegibilidade
from servico_matricula.matricula.contrato import (
    AlunoInelegivel,
    MatriculaDuplicada,
    PedidoMatricula,
    TurmaInexistente,
    TurmaSemVagas,
)
from servico_matricula.matricula.repositorio import RepositorioMatriculas
from servico_matricula.matricula.servico import ServicoMatricula
from servico_matricula.oferta.catalogo import CatalogoOferta
from servico_matricula.oferta.contrato import TurmaOfertada


@pytest.fixture
def servico():
    turmas = [
        TurmaOfertada("ES1-T01", "ES1", "Engenharia de Software I", 60),
        TurmaOfertada("ARQ1-T01", "ARQ1", "Arquitetura de Software", 1, ("ES1", "ALG2")),
    ]
    return ServicoMatricula(
        CatalogoOferta(turmas),
        ServicoElegibilidade(FachadaNucleoSimulada()),
        RepositorioMatriculas(),
    )


def confirmar(servico, aluno, turma):
    return asyncio.run(servico.confirmar(PedidoMatricula(aluno, turma)))


def test_confirma_matricula_de_aluno_elegivel(servico):
    comprovante = confirmar(servico, "000001", "ES1-T01")

    assert comprovante.numero == 1
    assert comprovante.codigo_turma == "ES1-T01"


def test_recusa_turma_inexistente(servico):
    with pytest.raises(TurmaInexistente):
        confirmar(servico, "000001", "XYZ-T99")


def test_recusa_aluno_inelegivel(servico):
    with pytest.raises(AlunoInelegivel, match="ALG2"):
        confirmar(servico, "000001", "ARQ1-T01")


def test_recusa_turma_lotada(servico):
    confirmar(servico, "000002", "ARQ1-T01")

    with pytest.raises(TurmaSemVagas):
        confirmar(servico, "000004", "ARQ1-T01")


def test_recusa_segunda_matricula_do_mesmo_aluno_na_turma(servico):
    confirmar(servico, "000001", "ES1-T01")

    with pytest.raises(MatriculaDuplicada):
        confirmar(servico, "000001", "ES1-T01")
