"""Fila de confirmação com capacidade limitada (tática de desempenho).

No pico da abertura, os pedidos chegam mais rápido do que o núcleo acadêmico
consegue atender. A fila guarda os pedidos e um número fixo de trabalhadores
os processa, de modo que o núcleo recebe no máximo esse número de chamadas
simultâneas. Quando a fila está cheia, o pedido é recusado na hora, em vez de
esperar sem limite, e o aluno recebe a orientação de repetir o pedido.
"""

import asyncio
from dataclasses import dataclass, field

from servico_matricula.matricula.contrato import ComprovanteMatricula, PedidoMatricula
from servico_matricula.matricula.servico import ServicoMatricula


class FilaCheia(Exception):
    """A fila atingiu a capacidade e não aceita novos pedidos."""


@dataclass
class _Item:
    pedido: PedidoMatricula
    resultado: asyncio.Future = field(default_factory=lambda: asyncio.get_running_loop().create_future())


class FilaConfirmacao:
    def __init__(self, servico: ServicoMatricula, trabalhadores: int = 32, capacidade: int = 2000):
        self._servico = servico
        self._quantidade_trabalhadores = trabalhadores
        self._capacidade = capacidade
        self._fila: asyncio.Queue[_Item] | None = None
        self._tarefas: list[asyncio.Task] = []

    async def iniciar(self) -> None:
        self._fila = asyncio.Queue(maxsize=self._capacidade)
        self._tarefas = [
            asyncio.create_task(self._trabalhar()) for _ in range(self._quantidade_trabalhadores)
        ]

    async def encerrar(self) -> None:
        for tarefa in self._tarefas:
            tarefa.cancel()
        await asyncio.gather(*self._tarefas, return_exceptions=True)
        self._tarefas = []

    def tamanho(self) -> int:
        return self._fila.qsize() if self._fila else 0

    async def submeter(self, pedido: PedidoMatricula) -> ComprovanteMatricula:
        """Coloca o pedido na fila e aguarda a confirmação feita por um trabalhador."""
        if self._fila is None:
            raise RuntimeError("Fila não iniciada")
        item = _Item(pedido)
        try:
            self._fila.put_nowait(item)
        except asyncio.QueueFull:
            raise FilaCheia("Fila de confirmação cheia") from None
        return await item.resultado

    async def _trabalhar(self) -> None:
        assert self._fila is not None
        while True:
            item = await self._fila.get()
            try:
                item.resultado.set_result(await self._servico.confirmar(item.pedido))
            except Exception as erro:  # a recusa volta para quem submeteu o pedido
                item.resultado.set_exception(erro)
            finally:
                self._fila.task_done()
