import asyncio

import pytest

from servico_matricula.elegibilidade.fachada_nucleo import FachadaNucleoSimulada
from servico_matricula.elegibilidade.verificador import ServicoElegibilidade


@pytest.fixture
def verificador():
    return ServicoElegibilidade(FachadaNucleoSimulada())


def verificar(verificador, matricula_aluno, pre_requisitos=()):
    return asyncio.run(verificador.verificar(matricula_aluno, pre_requisitos))


def test_aluno_regular_e_elegivel(verificador):
    assert verificar(verificador, "000002", ("ALG2",)).elegivel


def test_aluno_inexistente(verificador):
    resultado = verificar(verificador, "999999")

    assert not resultado.elegivel
    assert resultado.motivo == "Aluno não encontrado"


def test_aluno_inativo(verificador):
    assert verificar(verificador, "000097").motivo == "Aluno sem vínculo ativo"


def test_aluno_com_pendencia_financeira(verificador):
    assert verificar(verificador, "000050").motivo == "Aluno com pendência financeira"


def test_pre_requisito_nao_cursado(verificador):
    resultado = verificar(verificador, "000001", ("ALG2", "ES1"))

    assert not resultado.elegivel
    assert resultado.motivo == "Pré-requisitos não cursados: ALG2"


def test_nucleo_lento_alem_do_tempo_limite_levanta_indisponibilidade():
    from servico_matricula.elegibilidade.contrato import NucleoIndisponivel

    lento = ServicoElegibilidade(FachadaNucleoSimulada(latencia_s=0.5), tempo_limite_s=0.05)

    with pytest.raises(NucleoIndisponivel):
        verificar(lento, "000002")
