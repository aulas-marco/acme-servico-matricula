"""Regras de elegibilidade para a inscrição em turma."""

import asyncio

from servico_matricula.elegibilidade.contrato import NucleoIndisponivel, ResultadoElegibilidade
from servico_matricula.elegibilidade.fachada_nucleo import FachadaNucleoAcademico


class ServicoElegibilidade:
    """Implementação do contrato `VerificadorElegibilidade`."""

    def __init__(self, fachada: FachadaNucleoAcademico, tempo_limite_s: float = 2.0):
        self._fachada = fachada
        # Tática de disponibilidade: a chamada ao núcleo tem tempo limite, e
        # a falha é devolvida rápido em vez de prender o pedido e o trabalhador
        # da fila até o núcleo responder.
        self._tempo_limite_s = tempo_limite_s

    async def verificar(
        self, matricula_aluno: str, pre_requisitos: tuple[str, ...]
    ) -> ResultadoElegibilidade:
        try:
            situacao = await asyncio.wait_for(
                self._fachada.consultar_situacao(matricula_aluno), self._tempo_limite_s
            )
        except TimeoutError:
            raise NucleoIndisponivel("Núcleo acadêmico sem resposta no tempo limite") from None
        if situacao is None:
            return ResultadoElegibilidade(False, "Aluno não encontrado")
        if not situacao.ativo:
            return ResultadoElegibilidade(False, "Aluno sem vínculo ativo")
        if situacao.pendencia_financeira:
            return ResultadoElegibilidade(False, "Aluno com pendência financeira")
        faltantes = sorted(set(pre_requisitos) - situacao.disciplinas_cursadas)
        if faltantes:
            return ResultadoElegibilidade(
                False, "Pré-requisitos não cursados: " + ", ".join(faltantes)
            )
        return ResultadoElegibilidade(True)
