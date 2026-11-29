"""Teste de carga do pico de matrícula, usado como função de adequação.

Cada usuário simulado representa uma sessão de aluno na abertura da
matrícula: consulta a turma e pede a confirmação, com intervalo de 1 a 3
segundos entre as ações. Ao fim da execução, o teste compara o percentil 95
do tempo de confirmação com a meta de 4 segundos e a taxa de falhas com o
limite de 0,1%, e encerra com código de saída 1 quando um dos dois não é
atingido, o que reprova a execução na esteira.

O limite de falhas não consta do enunciado. Ele foi derivado da meta de
disponibilidade de 99,9% e é uma suposição a confirmar. Sem esse limite, uma
execução em que todas as confirmações falham rápido seria aprovada, porque
respostas de erro também entram no cálculo do percentil.
"""

import os
import random
import uuid

from locust import HttpUser, between, events, task
from locust.runners import WorkerRunner

META_P95_MS = int(os.environ.get("ACME_META_P95_MS", 4000))
LIMITE_TAXA_FALHAS = float(os.environ.get("ACME_LIMITE_TAXA_FALHAS", 0.001))
NOME_CONFIRMACAO = "POST /matriculas"

DISCIPLINAS = ("ALG1", "ALG2", "BD1", "ES1", "ARQ1", "RED1", "SO1", "CAL1", "EST1", "IA1")

# Respostas que encerram o pedido por regra de negócio e não indicam falha do
# serviço: aluno inelegível (422), turma lotada ou aluno já matriculado (409).
RECUSAS_DE_NEGOCIO = {409, 422}


class SessaoDeAluno(HttpUser):
    wait_time = between(1, 3)

    def on_start(self):
        # Alunos de número par cumprem os pré-requisitos de todas as turmas.
        self.matricula_aluno = f"{random.randrange(2, 38_401, 2):06d}"

    def _turma_sorteada(self) -> str:
        return f"{random.choice(DISCIPLINAS)}-T{random.randint(1, 20):02d}"

    @task(1)
    def consultar_turma(self):
        self.client.get(f"/ofertas/{self._turma_sorteada()}", name="GET /ofertas/{codigo}")

    @task(3)
    def confirmar_matricula(self):
        with self.client.post(
            "/matriculas",
            json={"matricula_aluno": self.matricula_aluno, "codigo_turma": self._turma_sorteada()},
            headers={"Idempotency-Key": str(uuid.uuid4())},
            name=NOME_CONFIRMACAO,
            catch_response=True,
        ) as resposta:
            if resposta.status_code == 201:
                resposta.success()
            elif resposta.status_code in RECUSAS_DE_NEGOCIO:
                resposta.success()
                # Contagem à parte das recusas, que entram no percentil 95 da
                # confirmação com tempo menor que o de uma confirmação completa.
                self.environment.events.request.fire(
                    request_type="RECUSA",
                    name=f"HTTP {resposta.status_code}",
                    response_time=0,
                    response_length=0,
                    exception=None,
                    context={},
                )
            else:
                resposta.failure(f"HTTP {resposta.status_code}")


@events.quitting.add_listener
def verificar_meta(environment, **_):
    """Função de adequação: percentil 95 da confirmação em até 4 segundos."""
    if isinstance(environment.runner, WorkerRunner):
        return  # na execução distribuída, só o processo coordenador avalia a meta
    estatistica = environment.stats.get(NOME_CONFIRMACAO, "POST")
    if estatistica.num_requests == 0:
        print("FUNÇÃO DE ADEQUAÇÃO REPROVADA: nenhuma confirmação foi executada")
        environment.process_exit_code = 1
        return

    p95_ms = estatistica.get_response_time_percentile(0.95)
    recusas = sum(
        environment.stats.get(f"HTTP {codigo}", "RECUSA").num_requests
        for codigo in RECUSAS_DE_NEGOCIO
    )
    print(
        f"Recusas por regra de negócio entre as confirmações: {recusas} "
        f"({recusas / estatistica.num_requests:.1%})"
    )
    taxa_falhas = estatistica.num_failures / estatistica.num_requests
    print(
        f"Confirmações: {estatistica.num_requests} | percentil 95: {p95_ms:.0f} ms "
        f"(meta: {META_P95_MS} ms) | falhas: {taxa_falhas:.2%} (limite: {LIMITE_TAXA_FALHAS:.2%})"
    )
    reprovacoes = []
    if p95_ms > META_P95_MS:
        reprovacoes.append("percentil 95 acima da meta")
    if taxa_falhas > LIMITE_TAXA_FALHAS:
        reprovacoes.append("taxa de falhas acima do limite")
    if reprovacoes:
        print("FUNÇÃO DE ADEQUAÇÃO REPROVADA: " + " e ".join(reprovacoes))
        environment.process_exit_code = 1
    else:
        print("FUNÇÃO DE ADEQUAÇÃO APROVADA")
