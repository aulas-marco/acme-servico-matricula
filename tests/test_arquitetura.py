"""Verificações da decisão pelo monolito modular que complementam o lint-imports."""

from pathlib import Path

import servico_matricula

RAIZ = Path(servico_matricula.__file__).parent
MODULOS = ("oferta", "elegibilidade", "matricula")


def test_cada_modulo_publica_um_contrato():
    for modulo in MODULOS:
        assert (RAIZ / modulo / "contrato.py").is_file(), f"{modulo} sem contrato.py"


def test_nao_ha_modulos_fora_da_decisao_registrada():
    pacotes = {p.name for p in RAIZ.iterdir() if (p / "__init__.py").is_file()}

    assert pacotes == set(MODULOS)
