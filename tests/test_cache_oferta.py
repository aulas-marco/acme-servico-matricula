import asyncio

from servico_matricula.oferta.cache import CacheOferta
from servico_matricula.oferta.catalogo import CatalogoOferta
from servico_matricula.oferta.contrato import TurmaOfertada


class CatalogoContado(CatalogoOferta):
    """Catálogo que conta as leituras que chegam até ele."""

    def __init__(self, turmas):
        super().__init__(turmas)
        self.leituras = 0

    async def obter_turma(self, codigo):
        self.leituras += 1
        return await super().obter_turma(codigo)


class RelogioManual:
    def __init__(self):
        self.agora = 0.0

    def __call__(self):
        return self.agora


TURMA = TurmaOfertada("ES1-T01", "ES1", "Engenharia de Software I", 2)


def test_segunda_leitura_da_turma_vem_do_cache():
    origem = CatalogoContado([TURMA])
    cache = CacheOferta(origem, validade_s=60, relogio=RelogioManual())

    asyncio.run(cache.obter_turma("ES1-T01"))
    asyncio.run(cache.obter_turma("ES1-T01"))

    assert origem.leituras == 1


def test_leitura_volta_a_origem_depois_da_validade():
    origem = CatalogoContado([TURMA])
    relogio = RelogioManual()
    cache = CacheOferta(origem, validade_s=60, relogio=relogio)

    asyncio.run(cache.obter_turma("ES1-T01"))
    relogio.agora = 61
    asyncio.run(cache.obter_turma("ES1-T01"))

    assert origem.leituras == 2


def test_vagas_nunca_passam_pelo_cache():
    cache = CacheOferta(CatalogoOferta([TURMA]), relogio=RelogioManual())

    async def cenario():
        antes = await cache.vagas_disponiveis("ES1-T01")
        await cache.reservar_vaga("ES1-T01")
        return antes, await cache.vagas_disponiveis("ES1-T01")

    assert asyncio.run(cenario()) == (2, 1)
