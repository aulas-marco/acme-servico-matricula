import pytest
from fastapi.testclient import TestClient

from servico_matricula.principal import criar_aplicacao


@pytest.fixture
def cliente():
    return TestClient(criar_aplicacao(latencia_nucleo_s=0, latencia_oferta_s=0))


def test_lista_turmas_ofertadas(cliente):
    resposta = cliente.get("/ofertas")

    assert resposta.status_code == 200
    assert len(resposta.json()) == 200


def test_confirma_matricula(cliente):
    resposta = cliente.post(
        "/matriculas", json={"matricula_aluno": "000002", "codigo_turma": "ALG2-T01"}
    )

    assert resposta.status_code == 201
    assert resposta.json()["codigo_turma"] == "ALG2-T01"


def test_recusa_aluno_inelegivel_com_422(cliente):
    resposta = cliente.post(
        "/matriculas", json={"matricula_aluno": "000050", "codigo_turma": "ES1-T01"}
    )

    assert resposta.status_code == 422
    assert resposta.json()["detail"] == "Aluno com pendência financeira"


def test_recusa_turma_inexistente_com_404(cliente):
    resposta = cliente.post(
        "/matriculas", json={"matricula_aluno": "000002", "codigo_turma": "XYZ-T99"}
    )

    assert resposta.status_code == 404
