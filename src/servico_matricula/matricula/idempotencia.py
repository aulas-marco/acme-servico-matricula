"""Confirmação idempotente por chave de idempotência (tática de desempenho).

Sob carga, o aluno clica de novo e o portal reenvia pedidos depois de tempo
esgotado. O cliente envia a mesma chave em todos os envios do mesmo pedido,
no cabeçalho HTTP `Idempotency-Key`. O primeiro envio é processado, e os
seguintes recebem o mesmo resultado, sem nova reserva de vaga e sem ocupar a
fila de confirmação. O registro fica em memória durante a vida do processo.
"""

import asyncio
from collections.abc import Awaitable, Callable

from servico_matricula.matricula.contrato import (
    ComprovanteMatricula,
    MatriculaRecusada,
    PedidoMatricula,
)


class ChaveReutilizada(Exception):
    """A mesma chave foi enviada com um pedido diferente."""


class RegistroIdempotencia:
    def __init__(self) -> None:
        self._resultados: dict[str, tuple[PedidoMatricula, asyncio.Future]] = {}

    async def executar(
        self,
        chave: str,
        pedido: PedidoMatricula,
        operacao: Callable[[PedidoMatricula], Awaitable[ComprovanteMatricula]],
    ) -> ComprovanteMatricula:
        registrado = self._resultados.get(chave)
        if registrado is not None:
            pedido_original, resultado = registrado
            if pedido_original != pedido:
                raise ChaveReutilizada("Chave de idempotência já usada em outro pedido")
            # Envio repetido: aguarda o mesmo resultado do primeiro envio,
            # mesmo que ele ainda esteja em processamento.
            return await asyncio.shield(resultado)

        resultado = asyncio.get_running_loop().create_future()
        self._resultados[chave] = (pedido, resultado)
        try:
            comprovante = await operacao(pedido)
        except MatriculaRecusada as recusa:
            # Recusa por regra de negócio é resultado definitivo do pedido.
            self._concluir_com_erro(resultado, recusa)
            raise
        except Exception as erro:
            # Falha transitória, como fila cheia: a chave é liberada para que
            # o reenvio do aluno seja processado de novo.
            del self._resultados[chave]
            self._concluir_com_erro(resultado, erro)
            raise
        resultado.set_result(comprovante)
        return comprovante

    @staticmethod
    def _concluir_com_erro(resultado: asyncio.Future, erro: Exception) -> None:
        resultado.set_exception(erro)
        resultado.exception()  # marca o erro como lido para o asyncio não emitir alerta
