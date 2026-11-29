# O teste de carga do pico de matrícula como função de adequação

> **Repositório do projeto:** https://github.com/aulas-marco/acme-servico-matricula. O estado do código ao fim desta etapa está na marca `06-teste-de-carga`. Para obtê-lo, execute `git clone https://github.com/aulas-marco/acme-servico-matricula.git`, entre na pasta `acme-servico-matricula` e execute `git checkout 06-teste-de-carga`.

## Pergunta de arquitetura

Como transformar a meta de confirmação em até 4 segundos para 95% das requisições com 5.800 sessões simultâneas numa verificação automática que aprova ou reprova o serviço? Como saber se essa verificação merece confiança?

## Contexto em diagrama

O serviço de matrícula é um dos contêineres da solução ACME e fica entre o *gateway* de APIs e a camada anticorrupção diante do núcleo COBOL.

![Visão de contêineres da solução ACME com o serviço de matrícula em destaque](figuras/solucao-conteineres.svg)

O recorte desta etapa troca o aluno, o portal e o *gateway* por um gerador de carga que simula as sessões do pico e chama o serviço diretamente. A camada anticorrupção continua simulada com 50 milissegundos de latência por chamada. Ao fim da execução, a função de adequação compara a métrica com o limite e devolve o resultado pelo código de saída do processo.

![Teste de carga como função de adequação com o gerador de carga, o serviço de matrícula e a comparação com os limites](figuras/06-teste-de-carga-funcao.svg)

## Conceitos e onde estão no código

Ford, Parsons e Kua definem função de adequação como o mecanismo que avalia de forma objetiva uma característica arquitetural. A função tem três componentes. A métrica é o que se mede, o limite separa o resultado aceitável do inaceitável e o resultado é a aprovação ou a reprovação. Nesta etapa a função de adequação é um teste de carga escrito com a ferramenta Locust.

### Teste de carga a partir do estímulo do cenário

O teste de carga submete o sistema ao volume de uso descrito no estímulo do cenário de desempenho e mede a resposta. Cada usuário simulado representa uma sessão de aluno na abertura da matrícula. A sessão espera de 1 a 3 segundos entre as ações e usa um aluno de número par, que cumpre os pré-requisitos de todas as turmas.

[`SessaoDeAluno`, em `carga/locustfile.py`](../../carga/locustfile.py#L34-L46)

```python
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
```

### Classificação das respostas

A meta mede o tempo de confirmação, por isso o teste precisa decidir quais respostas contam como sucesso. As recusas de negócio com os códigos 409 e 422 encerram o pedido por regra do domínio sem indicar falha do serviço. Qualquer outra resposta diferente de 201 conta como falha.

[`locustfile.py`](../../carga/locustfile.py#L29-L31)

```python
# Respostas que encerram o pedido por regra de negócio e não indicam falha do
# serviço: aluno inelegível (422), turma lotada ou aluno já matriculado (409).
RECUSAS_DE_NEGOCIO = {409, 422}
```

A confirmação tem peso 3 no decorador `task`, de modo que cada sessão faz em média três confirmações para cada consulta de turma.

[`SessaoDeAluno.confirmar_matricula`, em `carga/locustfile.py`](../../carga/locustfile.py#L48-L72)

```python
    @task(3)
    def confirmar_matricula(self):
        with self.client.post(
            "/matriculas",
            json={"matricula_aluno": self.matricula_aluno, "codigo_turma": self._turma_sorteada()},
            headers={"Idempotency-Key": str(uuid.uuid4())},
            name=NOME_CONFIRMACAO,
            catch_response=True,
        ) as resposta:
            if resposta.status_code == 201 or resposta.status_code in RECUSAS_DE_NEGOCIO:
                resposta.success()
            else:
                resposta.failure(f"HTTP {resposta.status_code}")
```

### Métrica, limite e resultado

A meta de tempo e o limite de falhas ficam no início do arquivo e podem ser alterados pelas variáveis de ambiente `ACME_META_P95_MS` e `ACME_LIMITE_TAXA_FALHAS`. A meta de 4.000 milissegundos vem do cenário de desempenho. O enunciado não fixa um limite de erro para o pico de matrícula. Por isso o limite de falhas de 0,1% é uma suposição derivada da disponibilidade de 99,9% exigida no enunciado.

[`locustfile.py`](../../carga/locustfile.py#L23-L24)

```python
META_P95_MS = int(os.environ.get("ACME_META_P95_MS", 4000))
LIMITE_TAXA_FALHAS = float(os.environ.get("ACME_LIMITE_TAXA_FALHAS", 0.001))
```

A função `verificar_meta` roda quando o Locust encerra a execução. Ela calcula o percentil 95 e a taxa de falhas da confirmação e compara cada valor com o limite correspondente. O resultado sai no código de saída do processo, que a esteira de integração lê como aprovação ou reprovação.

[`verificar_meta`, em `carga/locustfile.py`](../../carga/locustfile.py#L75-L109)

```python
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
```

Na execução distribuída o Locust cria um processo trabalhador por núcleo do processador. Só o processo coordenador tem as estatísticas consolidadas, por isso a função retorna logo no início quando roda num processo trabalhador.

```bash
scripts/teste-carga.sh curto
echo $?
```

### Função de adequação que reprova quando deve

A confiança numa função de adequação depende de uma execução em que ela reprova o serviço. Com a meta reduzida para 50 milissegundos pela variável de ambiente, a mesma execução curta termina com código de saída 1.

```bash
ACME_META_P95_MS=50 scripts/teste-carga.sh curto
echo $?
```

A primeira versão da função media só o tempo de resposta. Uma meta que mede o tempo sem medir o sucesso aprova um serviço que falha depressa, porque respostas de erro são rápidas e baixam o percentil. O cabeçalho do arquivo do teste registra esse defeito junto com a origem do limite de 0,1% de falhas.

[`locustfile.py`](../../carga/locustfile.py#L10-L13)

```python
O limite de falhas não consta do enunciado. Ele foi derivado da meta de
disponibilidade de 99,9% e é uma suposição a confirmar. Sem esse limite, uma
execução em que todas as confirmações falham rápido seria aprovada, porque
respostas de erro também entram no cálculo do percentil.
```

### Código de saída e ambiente inválido

O código de saída é o número que um programa devolve ao terminar e que a esteira de integração lê como resultado. O script usa 0 para aprovado e 1 para reprovado, reservando o código 2 para o teste que não chegou a executar. O cabeçalho do script define também o modo curto com 50 sessões por 15 segundos e o modo completo com 5.800 sessões por 10 minutos.

[`teste-carga.sh`](../../scripts/teste-carga.sh#L4-L21)

```bash
# Uso: scripts/teste-carga.sh [curto|completo]
#   curto     50 sessões, 10 novas por segundo, 15 segundos (padrão)
#   completo  5.800 sessões, 100 novas por segundo, 10 minutos
#
# O código de saída é o do teste de carga: 0 quando a meta do percentil 95
# e o limite de falhas são atingidos e 1 quando não são. O código 2 indica
# que o teste não chegou a executar.
set -euo pipefail

MODO="${1:-curto}"
PORTA="${ACME_PORTA:-8000}"
cd "$(dirname "$0")/.."

case "$MODO" in
  curto)    SESSOES=50;   TAXA=10;  DURACAO=15s; DISTRIBUICAO=() ;;
  completo) SESSOES=5800; TAXA=100; DURACAO=10m; DISTRIBUICAO=(--processes -1) ;;
  *) echo "Modo desconhecido: $MODO (use curto ou completo)"; exit 2 ;;
esac
```

O código 2 separa o ambiente inválido da reprovação do serviço, de modo que a esteira não confunde uma porta ocupada com um defeito de desempenho. Antes de iniciar o serviço o script confere se a porta já está ocupada. Depois de iniciá-lo o script confere se a rota de saúde responde dentro de 15 segundos.

[`teste-carga.sh`](../../scripts/teste-carga.sh#L26-L29)

```bash
if curl -sf "http://localhost:$PORTA/saude" > /dev/null 2>&1 || lsof -nP -iTCP:"$PORTA" -sTCP:LISTEN > /dev/null 2>&1; then
  echo "A porta $PORTA já está em uso. Encerre o processo ou defina outra porta em ACME_PORTA."
  exit 2
fi
```

Com outro processo escutando na porta 8000, o script termina com código 2 sem executar o teste. O arquivo [exemplo-curto-terminal.txt](../../carga/resultados/exemplo-curto-terminal.txt) guarda o resultado de uma execução curta aprovada. A folga entre o percentil medido e a meta de 4.000 milissegundos se explica pelo núcleo simulado e pela carga de 50 sessões, muito menor que a do pico. O modo completo executa as 5.800 sessões com um processo do Locust por núcleo do processador.

```bash
scripts/teste-carga.sh completo
```

## Artefatos ligados

O teste de carga verifica o cenário de desempenho de [cenarios-qualidade.md](../cenarios-qualidade.md) e as [táticas de desempenho](../taticas-desempenho.md). A [tabela de rastreabilidade](../rastreabilidade.md) troca a verificação pendente desse cenário pelo teste de carga. O [README](../../README.md) ganhou a seção "Teste de carga". Em relação à marca anterior, esta etapa acrescenta o arquivo do teste de carga com o script de execução e o exemplo de resultado curto.

## Verificação da etapa

A reprovação provocada com a meta de 50 milissegundos mostra que o limite de tempo funciona. O principal defeito desta etapa só apareceu na leitura do relatório completo de uma execução.

| Item conferido | Resultado nesta marca |
| --- | --- |
| A função reprova quando o percentil passa da meta | Conferido com a meta reduzida para 50 milissegundos |
| A função reprova quando as confirmações falham | Corrigido. A primeira execução completa aprovou a meta com percentil 95 de 6 milissegundos e 100% de falhas porque outro processo ocupava a porta 8000. A função passou a exigir também taxa de falhas de até 0,1% |
| A execução distribuída produz um único resultado | Corrigido. A verificação rodava também no processo trabalhador sem estatísticas e passou a rodar só no processo coordenador |
| O script distingue ambiente inválido de reprovação | Corrigido com o código 2 para porta em uso ou serviço sem resposta |
| O limite de 0,1% de falhas tem origem | Marcado como suposição derivada da disponibilidade de 99,9% |
| O modo completo com 5.800 sessões foi executado | Pendente nesta marca. A execução completa está registrada na etapa `08-revisao` |

## Referências

- Neal Ford, Rebecca Parsons e Patrick Kua. *Building Evolutionary Architectures*. O'Reilly, 2017.
