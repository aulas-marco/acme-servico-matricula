"""Regras de elegibilidade para a inscrição em turma."""

from servico_matricula.elegibilidade.contrato import ResultadoElegibilidade
from servico_matricula.elegibilidade.fachada_nucleo import FachadaNucleoAcademico


class ServicoElegibilidade:
    """Implementação do contrato `VerificadorElegibilidade`."""

    def __init__(self, fachada: FachadaNucleoAcademico):
        self._fachada = fachada

    async def verificar(
        self, matricula_aluno: str, pre_requisitos: tuple[str, ...]
    ) -> ResultadoElegibilidade:
        situacao = await self._fachada.consultar_situacao(matricula_aluno)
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
