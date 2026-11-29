import asyncio
from datetime import datetime, timezone

import pytest

from servico_matricula.matricula.contrato import ComprovanteMatricula, PedidoMatricula
from servico_matricula.matricula.fila import FilaCheia
from servico_matricula.matricula.idempotencia import ChaveReutilizada, RegistroIdempotencia

PEDIDO = PedidoMatricula("000002", "ES1-T01")


class Operacao:
    def __init__(self, falhas_transitorias=0):
        self.chamadas = 0
        self.falhas_transitorias = falhas_transitorias

    async def __call__(self, pedido):
        self.chamadas += 1
        await asyncio.sleep(0.01)
        if self.chamadas <= self.falhas_transitorias:
            raise FilaCheia("Fila de confirmação cheia")
        return ComprovanteMatricula(self.chamadas, pedido.matricula_aluno, pedido.codigo_turma, datetime.now(timezone.utc))


def test_envios_simultaneos_com_a_mesma_chave_executam_uma_vez():
    operacao = Operacao()
    registro = RegistroIdempotencia()

    async def cenario():
        return await asyncio.gather(*(registro.executar("k1", PEDIDO, operacao) for _ in range(5)))

    comprovantes = asyncio.run(cenario())

    assert operacao.chamadas == 1
    assert len(set(comprovantes)) == 1


def test_chave_reutilizada_em_outro_pedido_e_recusada():
    registro = RegistroIdempotencia()

    async def cenario():
        await registro.executar("k1", PEDIDO, Operacao())
        await registro.executar("k1", PedidoMatricula("000004", "ES1-T01"), Operacao())

    with pytest.raises(ChaveReutilizada):
        asyncio.run(cenario())


def test_falha_transitoria_libera_a_chave_para_novo_envio():
    operacao = Operacao(falhas_transitorias=1)
    registro = RegistroIdempotencia()

    async def cenario():
        with pytest.raises(FilaCheia):
            await registro.executar("k1", PEDIDO, operacao)
        return await registro.executar("k1", PEDIDO, operacao)

    assert asyncio.run(cenario()).numero == 2
