"""Raiz de composição do serviço de matrícula.

Este arquivo é o único que conhece as implementações concretas dos módulos.
Ele cria cada módulo, liga os contratos, aplica as táticas de desempenho e
publica as rotas HTTP.
"""

import os
from contextlib import asynccontextmanager

from fastapi import FastAPI

from servico_matricula import __version__
from servico_matricula.elegibilidade.fachada_nucleo import FachadaNucleoSimulada
from servico_matricula.elegibilidade.verificador import ServicoElegibilidade
from servico_matricula.matricula import api as api_matricula
from servico_matricula.matricula.fila import FilaConfirmacao
from servico_matricula.matricula.idempotencia import RegistroIdempotencia
from servico_matricula.matricula.repositorio import RepositorioMatriculas
from servico_matricula.matricula.servico import ServicoMatricula
from servico_matricula.oferta import api as api_oferta
from servico_matricula.oferta.cache import CacheOferta
from servico_matricula.oferta.catalogo import CatalogoOferta, gerar_turmas


def _inteiro_do_ambiente(nome: str, padrao: int) -> int:
    return int(os.environ.get(nome, padrao))


def criar_aplicacao(
    latencia_nucleo_s: float | None = None,
    latencia_oferta_s: float | None = None,
    trabalhadores_fila: int | None = None,
    capacidade_fila: int | None = None,
    tempo_limite_nucleo_s: float | None = None,
) -> FastAPI:
    """Monta a aplicação. Parâmetros omitidos são lidos das variáveis de ambiente."""
    if latencia_nucleo_s is None:
        latencia_nucleo_s = _inteiro_do_ambiente("ACME_LATENCIA_NUCLEO_MS", 50) / 1000
    if latencia_oferta_s is None:
        latencia_oferta_s = _inteiro_do_ambiente("ACME_LATENCIA_OFERTA_MS", 20) / 1000
    if trabalhadores_fila is None:
        trabalhadores_fila = _inteiro_do_ambiente("ACME_TRABALHADORES_FILA", 32)
    if capacidade_fila is None:
        capacidade_fila = _inteiro_do_ambiente("ACME_CAPACIDADE_FILA", 2000)
    if tempo_limite_nucleo_s is None:
        tempo_limite_nucleo_s = _inteiro_do_ambiente("ACME_TEMPO_LIMITE_NUCLEO_MS", 2000) / 1000

    catalogo = CatalogoOferta(gerar_turmas(), latencia_leitura_s=latencia_oferta_s)
    oferta = CacheOferta(catalogo, validade_s=60.0)
    elegibilidade = ServicoElegibilidade(
        FachadaNucleoSimulada(latencia_s=latencia_nucleo_s), tempo_limite_s=tempo_limite_nucleo_s
    )
    matricula = ServicoMatricula(oferta, elegibilidade, RepositorioMatriculas())
    fila = FilaConfirmacao(matricula, trabalhadores=trabalhadores_fila, capacidade=capacidade_fila)

    @asynccontextmanager
    async def ciclo_de_vida(_: FastAPI):
        await fila.iniciar()
        yield
        await fila.encerrar()

    aplicacao = FastAPI(
        title="Serviço de matrícula da ACME", version=__version__, lifespan=ciclo_de_vida
    )

    @aplicacao.get("/saude")
    def saude() -> dict[str, str]:
        """Informa que o processo está no ar e responde a requisições."""
        return {"situacao": "ok", "versao": __version__}

    aplicacao.include_router(api_oferta.criar_rotas(oferta))
    aplicacao.include_router(api_matricula.criar_rotas(fila, RegistroIdempotencia()))
    return aplicacao


app = criar_aplicacao()
