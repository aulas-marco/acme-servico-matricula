"""Raiz de composição do serviço de matrícula.

Este arquivo é o único que conhece as implementações concretas dos módulos.
Ele cria cada módulo, liga os contratos e publica as rotas HTTP.
"""

import os

from fastapi import FastAPI

from servico_matricula import __version__
from servico_matricula.elegibilidade.fachada_nucleo import FachadaNucleoSimulada
from servico_matricula.elegibilidade.verificador import ServicoElegibilidade
from servico_matricula.matricula import api as api_matricula
from servico_matricula.matricula.repositorio import RepositorioMatriculas
from servico_matricula.matricula.servico import ServicoMatricula
from servico_matricula.oferta import api as api_oferta
from servico_matricula.oferta.catalogo import CatalogoOferta, gerar_turmas


def _milissegundos_do_ambiente(nome: str, padrao: int) -> float:
    return int(os.environ.get(nome, padrao)) / 1000


def criar_aplicacao(
    latencia_nucleo_s: float | None = None,
    latencia_oferta_s: float | None = None,
) -> FastAPI:
    """Monta a aplicação. Sem argumentos, lê as latências simuladas do ambiente."""
    if latencia_nucleo_s is None:
        latencia_nucleo_s = _milissegundos_do_ambiente("ACME_LATENCIA_NUCLEO_MS", 50)
    if latencia_oferta_s is None:
        latencia_oferta_s = _milissegundos_do_ambiente("ACME_LATENCIA_OFERTA_MS", 20)

    oferta = CatalogoOferta(gerar_turmas(), latencia_leitura_s=latencia_oferta_s)
    elegibilidade = ServicoElegibilidade(FachadaNucleoSimulada(latencia_s=latencia_nucleo_s))
    matricula = ServicoMatricula(oferta, elegibilidade, RepositorioMatriculas())

    aplicacao = FastAPI(title="Serviço de matrícula da ACME", version=__version__)

    @aplicacao.get("/saude")
    def saude() -> dict[str, str]:
        """Informa que o processo está no ar e responde a requisições."""
        return {"situacao": "ok", "versao": __version__}

    aplicacao.include_router(api_oferta.criar_rotas(oferta))
    aplicacao.include_router(api_matricula.criar_rotas(matricula))
    return aplicacao


app = criar_aplicacao()
