import pytest
from fastapi.testclient import TestClient

from servico_matricula.principal import criar_aplicacao


@pytest.fixture
def cliente():
    # O bloco with executa o ciclo de vida da aplicação, que inicia a fila.
    with TestClient(criar_aplicacao(latencia_nucleo_s=0, latencia_oferta_s=0)) as cliente:
        yield cliente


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


def test_envio_repetido_com_a_mesma_chave_devolve_a_mesma_confirmacao(cliente):
    pedido = {"matricula_aluno": "000002", "codigo_turma": "BD1-T01"}
    cabecalho = {"Idempotency-Key": "pedido-000002-BD1-T01"}

    primeira = cliente.post("/matriculas", json=pedido, headers=cabecalho)
    segunda = cliente.post("/matriculas", json=pedido, headers=cabecalho)

    assert primeira.status_code == segunda.status_code == 201
    assert primeira.json() == segunda.json()
    assert cliente.get("/ofertas/BD1-T01").json()["vagas_disponiveis"] == 59


def test_mesma_chave_em_pedido_diferente_e_recusada(cliente):
    cabecalho = {"Idempotency-Key": "chave-unica"}
    cliente.post(
        "/matriculas", json={"matricula_aluno": "000002", "codigo_turma": "BD1-T01"}, headers=cabecalho
    )

    resposta = cliente.post(
        "/matriculas", json={"matricula_aluno": "000004", "codigo_turma": "BD1-T01"}, headers=cabecalho
    )

    assert resposta.status_code == 422


def test_nucleo_lento_devolve_503_dentro_do_tempo_limite():
    import time

    aplicacao = criar_aplicacao(latencia_nucleo_s=1.0, latencia_oferta_s=0, tempo_limite_nucleo_s=0.1)
    with TestClient(aplicacao) as cliente:
        inicio = time.monotonic()
        resposta = cliente.post(
            "/matriculas", json={"matricula_aluno": "000002", "codigo_turma": "ES1-T01"}
        )
        duracao = time.monotonic() - inicio

    assert resposta.status_code == 503
    assert resposta.headers["Retry-After"] == "5"
    assert duracao < 0.5
    with TestClient(aplicacao) as cliente:
        assert cliente.get("/ofertas/ES1-T01").status_code == 200
