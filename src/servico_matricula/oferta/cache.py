"""Cache de leitura do catálogo de turmas (tática de desempenho).

A descrição das turmas não muda durante a janela de matrícula, por isso pode
ser guardada em memória por um tempo de validade. O número de vagas muda a
cada confirmação e por isso nunca passa pelo cache: a consulta e a reserva de
vagas vão sempre direto ao catálogo.
"""

import time
from collections.abc import Callable

from servico_matricula.oferta.contrato import ConsultaOferta, TurmaOfertada


class CacheOferta:
    """Envolve outra implementação de `ConsultaOferta` e respeita o mesmo contrato."""

    def __init__(
        self,
        origem: ConsultaOferta,
        validade_s: float = 60.0,
        relogio: Callable[[], float] = time.monotonic,
    ):
        self._origem = origem
        self._validade_s = validade_s
        self._relogio = relogio
        self._turmas: dict[str, tuple[float, TurmaOfertada | None]] = {}
        self._lista: tuple[float, list[TurmaOfertada]] | None = None

    def _valido(self, guardado_em: float) -> bool:
        return self._relogio() - guardado_em < self._validade_s

    async def listar_turmas(self) -> list[TurmaOfertada]:
        if self._lista is None or not self._valido(self._lista[0]):
            self._lista = (self._relogio(), await self._origem.listar_turmas())
        return self._lista[1]

    async def obter_turma(self, codigo: str) -> TurmaOfertada | None:
        guardado = self._turmas.get(codigo)
        if guardado is None or not self._valido(guardado[0]):
            guardado = (self._relogio(), await self._origem.obter_turma(codigo))
            self._turmas[codigo] = guardado
        return guardado[1]

    async def vagas_disponiveis(self, codigo: str) -> int:
        return await self._origem.vagas_disponiveis(codigo)

    async def reservar_vaga(self, codigo: str) -> bool:
        return await self._origem.reservar_vaga(codigo)
