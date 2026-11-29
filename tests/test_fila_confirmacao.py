import asyncio
from datetime import datetime, timezone

import pytest

from servico_matricula.matricula.contrato import ComprovanteMatricula, PedidoMatricula, TurmaSemVagas
from servico_matricula.matricula.fila import FilaCheia, FilaConfirmacao


class ServicoLento:
    """Substituto do serviço de matrícula que mede a concorrência recebida."""

    def __init__(self, duracao_s=0.01, recusar=False):
        self.duracao_s = duracao_s
        self.recusar = recusar
        self.em_execucao = 0
        self.maximo_simultaneo = 0

    async def confirmar(self, pedido):
        self.em_execucao += 1
        self.maximo_simultaneo = max(self.maximo_simultaneo, self.em_execucao)
        await asyncio.sleep(self.duracao_s)
        self.em_execucao -= 1
        if self.recusar:
            raise TurmaSemVagas("Turma sem vagas")
        return ComprovanteMatricula(1, pedido.matricula_aluno, pedido.codigo_turma, datetime.now(timezone.utc))


def pedido(numero):
    return PedidoMatricula(f"{numero:06d}", "ES1-T01")


def test_trabalhadores_limitam_a_concorrencia_sobre_o_servico():
    servico = ServicoLento()

    async def cenario():
        fila = FilaConfirmacao(servico, trabalhadores=4, capacidade=100)
        await fila.iniciar()
        comprovantes = await asyncio.gather(*(fila.submeter(pedido(n)) for n in range(1, 41)))
        await fila.encerrar()
        return comprovantes

    assert len(asyncio.run(cenario())) == 40
    assert servico.maximo_simultaneo == 4


def test_fila_cheia_recusa_o_pedido_na_hora():
    async def cenario():
        fila = FilaConfirmacao(ServicoLento(duracao_s=0.5), trabalhadores=1, capacidade=1)
        await fila.iniciar()
        primeiro = asyncio.create_task(fila.submeter(pedido(1)))
        await asyncio.sleep(0.01)  # o trabalhador retira o primeiro pedido da fila
        segundo = asyncio.create_task(fila.submeter(pedido(2)))
        await asyncio.sleep(0)  # o segundo pedido ocupa a única posição da fila
        try:
            await fila.submeter(pedido(3))
        finally:
            await fila.encerrar()
            for tarefa in (primeiro, segundo):
                tarefa.cancel()

    with pytest.raises(FilaCheia):
        asyncio.run(cenario())


def test_recusa_de_negocio_volta_para_quem_submeteu():
    async def cenario():
        fila = FilaConfirmacao(ServicoLento(recusar=True), trabalhadores=1)
        await fila.iniciar()
        try:
            await fila.submeter(pedido(1))
        finally:
            await fila.encerrar()

    with pytest.raises(TurmaSemVagas):
        asyncio.run(cenario())
