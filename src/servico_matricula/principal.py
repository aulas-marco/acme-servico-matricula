"""Ponto de entrada HTTP do serviço de matrícula.

Neste estado do repositório o serviço expõe apenas a verificação de saúde.
Os módulos de negócio entram nas etapas seguintes do projeto.
"""

from fastapi import FastAPI

from servico_matricula import __version__

app = FastAPI(title="Serviço de matrícula da ACME", version=__version__)


@app.get("/saude")
def saude() -> dict[str, str]:
    """Informa que o processo está no ar e responde a requisições."""
    return {"situacao": "ok", "versao": __version__}
