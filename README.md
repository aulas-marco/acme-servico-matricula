# Serviço de matrícula da ACME

Projeto prático da disciplina Projeto de Arquitetura de Software, do curso de especialização em Arquitetura de Software Distribuído da PUC Minas. O repositório leva a arquitetura da solução ACME até o código de um de seus contêineres, o serviço de matrícula. O enunciado com o contexto, os requisitos e as restrições do serviço está em [`docs/enunciado.md`](docs/enunciado.md).

## Como obter o código

O repositório é público e fica em https://github.com/aulas-marco/acme-servico-matricula. Para obter uma cópia local e entrar na pasta do projeto:

```bash
git clone https://github.com/aulas-marco/acme-servico-matricula.git
cd acme-servico-matricula
```

## Estado do código por vídeo

Cada vídeo prático corresponde a uma marca (*tag*) do Git, a começar pelo primeiro vídeo, que parte do repositório vazio. Nos demais vídeos, o estado inicial do código é a marca do vídeo anterior e o estado final é a marca do próprio vídeo. A tabela abaixo lista as oito marcas na ordem dos vídeos, de `01-contexto` a `08-revisao`.

| Marca | Vídeo |
| --- | --- |
| `01-contexto` | Projeto prático: o serviço de matrícula como parte da solução ACME |
| `02-cenarios` | Projeto prático: cenários de qualidade do serviço de matrícula |
| `03-modulos` | Projeto prático: do contêiner aos componentes em Python |
| `04-adr` | Projeto prático: o ADR do estilo interno e a rastreabilidade até o código |
| `05-taticas` | Projeto prático: táticas de desempenho para o pico de matrícula |
| `06-teste-de-carga` | Projeto prático: o teste de carga do pico de matrícula como função de adequação |
| `07-esteira` | Projeto prático: as funções de adequação na esteira de integração contínua |
| `08-revisao` | Projeto prático: revisão de ponta a ponta do serviço de matrícula |

Para reproduzir o estado do fim de um vídeo:

```bash
git checkout 03-modulos
```

Para comparar o que mudou durante um vídeo:

```bash
git diff 02-cenarios 03-modulos --stat
```

## Plataforma

A tabela abaixo relaciona cada técnica usada no projeto ao produto que a realiza neste repositório.

| Técnica | Produto neste repositório |
| --- | --- |
| Linguagem | Python 3.12 |
| Interface HTTP do serviço | FastAPI, servida pelo Uvicorn |
| Testes automatizados | pytest |
| Função de adequação para as fronteiras entre módulos | import-linter |
| Função de adequação para o desempenho (teste de carga) | Locust |
| Modelo C4 como código | Structurizr DSL |
| Esteira de integração contínua | GitHub Actions |

## Preparação do ambiente

Requisitos: Python 3.12 e Git.

```bash
python3.12 -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
pytest
lint-imports
```

Para iniciar o serviço localmente:

```bash
uvicorn servico_matricula.principal:app --port 8000
curl http://localhost:8000/saude
curl http://localhost:8000/ofertas/ES1-T01
curl -X POST http://localhost:8000/matriculas \
  -H 'Content-Type: application/json' \
  -H 'Idempotency-Key: pedido-000002-ES1-T01' \
  -d '{"matricula_aluno": "000002", "codigo_turma": "ES1-T01"}'
```

Os alunos simulados vão de `000001` a `038400`. As turmas seguem o padrão `<disciplina>-T<nn>`, como `ES1-T01` e `ARQ1-T20`. As variáveis de ambiente `ACME_LATENCIA_NUCLEO_MS` e `ACME_LATENCIA_OFERTA_MS` definem as latências simuladas do núcleo acadêmico e da leitura do catálogo de turmas, com padrão de 50 e 20 milissegundos. O documento [`docs/taticas-desempenho.md`](docs/taticas-desempenho.md) descreve as variáveis `ACME_TRABALHADORES_FILA` e `ACME_CAPACIDADE_FILA`, que definem o número de trabalhadores e a capacidade da fila de confirmação.

## Teste de carga

O teste de carga é a função de adequação do cenário de desempenho. O script `scripts/teste-carga.sh` inicia o serviço na porta 8000 ou na porta definida em `ACME_PORTA`. Em seguida executa o Locust sem interface gráfica e encerra o serviço ao fim. O script devolve o código de saída 1 quando o percentil 95 da confirmação passa de 4 segundos ou quando a taxa de falhas passa de 0,1%.

```bash
source .venv/bin/activate
scripts/teste-carga.sh curto      # 50 sessões, 10 novas por segundo, 15 segundos
scripts/teste-carga.sh completo   # 5.800 sessões, 100 novas por segundo, 10 minutos
```

Cada execução grava as estatísticas em `carga/resultados/execucao-*`, arquivos que ficam fora do controle de versão. O resultado de uma execução curta está guardado como exemplo em `carga/resultados/exemplo-curto-terminal.txt`. O modo completo distribui os usuários simulados por todos os núcleos de processador da máquina com a opção `--processes -1` do Locust e exige uma máquina com folga de memória. O serviço roda num único processo do Uvicorn, porque o estado das matrículas fica em memória.

## Esteira de integração contínua

O arquivo `.github/workflows/ci.yml` define a esteira executada pelo GitHub Actions a cada envio para a *branch* `main` e a cada *pull request*. O primeiro trabalho executa os testes com `pytest` e os contratos de dependência com `lint-imports`. O segundo trabalho só começa quando o primeiro passa, executa `scripts/teste-carga.sh curto` e guarda as estatísticas como artefato da execução. O terceiro trabalho valida o modelo C4 escrito em Structurizr DSL. A esteira pode ser executada localmente com o `act`, ferramenta que reproduz os trabalhos do GitHub Actions em contêineres Docker. No comando `act push -P ubuntu-latest=catthehacker/ubuntu:act-latest --artifact-server-path /tmp/artefatos`, a última opção cria o servidor local que recebe o artefato do teste de carga.

## Modelo C4

O modelo C4 está escrito em Structurizr DSL no arquivo `docs/c4/workspace.dsl`, com as visões de contexto, de contêineres e de componentes do serviço de matrícula. A validação local usa a imagem Docker oficial do Structurizr:

```bash
docker run --rm -v "$PWD/docs/c4:/w" structurizr/structurizr validate -workspace /w/workspace.dsl
docker run --rm -v "$PWD/docs/c4:/w" structurizr/structurizr export -workspace /w/workspace.dsl -format mermaid -output /w/saida
```

O segundo comando exporta as três visões em formato Mermaid para a pasta `docs/c4/saida`, que fica fora do controle de versão. O terceiro trabalho da esteira de integração contínua repete a validação a cada alteração do modelo.

## Estrutura do repositório

| Caminho | Conteúdo |
| --- | --- |
| `docs/enunciado.md` | Contexto da solução ACME, recorte do contêiner, requisitos e restrições |
| `docs/conceitos/` | Conceitos de arquitetura de cada etapa, com diagramas, fontes e a ligação de cada conceito ao código e ao comando que o verifica |
| `docs/cenarios-qualidade.md` | Cenários de qualidade de desempenho e de disponibilidade, com a conferência de cada cenário |
| `docs/adr/` | Registros de decisão arquitetural no formato de Nygard |
| `docs/taticas-desempenho.md` | Fila, idempotência e cache aplicados ao pico de matrícula, com os parâmetros de execução |
| `docs/revisao.md` | Método de conferência, correções registradas e achados da revisão de ponta a ponta |
| `docs/c4/workspace.dsl` | Modelo C4 como código nos níveis de contexto, contêiner e componente |
| `docs/rastreabilidade.md` | Ligação entre cenário de qualidade, decisão, código e verificação |
| `src/servico_matricula/principal.py` | Raiz de composição: cria os módulos, liga os contratos e publica as rotas HTTP |
| `src/servico_matricula/oferta/` | Módulo de oferta: turmas abertas no período e controle de vagas |
| `src/servico_matricula/elegibilidade/` | Módulo de elegibilidade: situação do aluno no núcleo acadêmico e pré-requisitos |
| `src/servico_matricula/matricula/` | Módulo de matrícula: confirmação da inscrição na turma |
| `tests/` | Testes automatizados |
| `carga/locustfile.py` | Teste de carga do pico de matrícula, com a verificação automática da meta |
| `.github/workflows/ci.yml` | Esteira de integração contínua com testes, contratos de dependência e teste de carga reduzido |
| `scripts/teste-carga.sh` | Inicia o serviço, executa o teste de carga e encerra o serviço |
| `pyproject.toml` | Dependências, configuração dos testes e contratos de dependência entre módulos |
