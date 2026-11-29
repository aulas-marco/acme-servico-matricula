from fastapi.testclient import TestClient

from servico_matricula.principal import app


def test_saude_responde_ok():
    cliente = TestClient(app)

    resposta = cliente.get("/saude")

    assert resposta.status_code == 200
    assert resposta.json()["situacao"] == "ok"
