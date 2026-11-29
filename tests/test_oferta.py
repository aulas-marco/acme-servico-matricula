import asyncio

from servico_matricula.oferta.catalogo import CatalogoOferta, gerar_turmas
from servico_matricula.oferta.contrato import TurmaOfertada


def test_catalogo_padrao_tem_200_turmas_de_60_vagas():
    turmas = gerar_turmas()

    assert len(turmas) == 200
    assert {t.vagas_totais for t in turmas} == {60}


def test_reserva_ate_esgotar_as_vagas():
    catalogo = CatalogoOferta([TurmaOfertada("BD1-T01", "BD1", "Banco de Dados I", 2)])

    reservas = [asyncio.run(catalogo.reservar_vaga("BD1-T01")) for _ in range(3)]

    assert reservas == [True, True, False]
    assert asyncio.run(catalogo.vagas_disponiveis("BD1-T01")) == 0


def test_turma_inexistente_devolve_none():
    catalogo = CatalogoOferta(gerar_turmas())

    assert asyncio.run(catalogo.obter_turma("XYZ-T99")) is None
