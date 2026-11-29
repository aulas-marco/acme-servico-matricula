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
```

## Estrutura do repositório

| Caminho | Conteúdo |
| --- | --- |
| `docs/enunciado.md` | Contexto da solução ACME, recorte do contêiner, requisitos e restrições |
| `docs/conceitos/` | Conceitos de arquitetura de cada etapa, com diagramas, fontes e a ligação de cada conceito ao código e ao comando que o verifica |
| `docs/cenarios-qualidade.md` | Cenários de qualidade de desempenho e de disponibilidade, com a conferência de cada cenário |
| `src/servico_matricula/` | Código do serviço |
| `tests/` | Testes automatizados |
| `pyproject.toml` | Dependências, configuração dos testes e contratos de dependência entre módulos |
