"""Gera as figuras SVG de docs/conceitos.

A visão de contêineres é comum a todas as etapas. As figuras próprias de cada
etapa ficam nos scripts NN-<marca>.py desta pasta, e cada marca do repositório
traz os scripts das etapas concluídas até ela.

Uso, a partir da raiz do repositório:

    python docs/conceitos/figuras/gerar.py
"""
import glob
import os
import runpy

from lib import Figura, AMA, AZ2, AZCL
from solucao import PASTA, desenhar_conteineres, legenda, salvar


def visao_conteineres() -> None:
    f = Figura(
        "Visão de contêineres da solução ACME",
        "O aluno usa o portal e o aplicativo, que chamam o gateway de APIs. O gateway encaminha a "
        "requisição ao serviço de matrícula, destacado dentro da fronteira do escopo da disciplina. "
        "O serviço consulta a camada anticorrupção, que chama o núcleo COBOL, que lê e grava no banco Oracle.",
    )
    desenhar_conteineres(f)
    legenda(f, 80, 300, [
        (AMA, AZCL, "Contêiner tratado na disciplina"),
        (AZ2, "#FFFFFF", "Fronteira tracejada: escopo da disciplina"),
    ])
    salvar(f, "solucao-conteineres")


if __name__ == "__main__":
    visao_conteineres()
    for script in sorted(glob.glob(os.path.join(PASTA, "[0-9][0-9]-*.py"))):
        runpy.run_path(script)
    print("ok")
