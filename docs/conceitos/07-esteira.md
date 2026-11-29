# As funções de adequação na esteira de integração contínua

> **Repositório do projeto:** https://github.com/aulas-marco/acme-servico-matricula. O estado do código ao fim desta etapa está na marca `07-esteira`. Para obtê-lo, execute `git clone https://github.com/aulas-marco/acme-servico-matricula.git`, entre na pasta `acme-servico-matricula` e execute `git checkout 07-esteira`.

## Pergunta de arquitetura

Como garantir que os contratos de dependência e o teste de carga sejam executados a cada alteração do código sem depender de alguém lembrar de executá-los? O que essa execução automática consegue provar sobre a arquitetura?

## Contexto em diagrama

O serviço de matrícula é um dos contêineres da solução ACME e fica entre o *gateway* de APIs e a camada anticorrupção diante do núcleo COBOL. As funções de adequação desta etapa verificam esse contêiner a cada alteração do código.

![Visão de contêineres da solução ACME com o serviço de matrícula em destaque](figuras/solucao-conteineres.svg)

O recorte desta etapa é a esteira de integração contínua definida no próprio repositório. Uma alteração enviada ao repositório aciona o trabalho de testes e contratos de dependência, seguido do trabalho de teste de carga reduzido, que só começa quando o primeiro termina sem falha.

![Esteira de integração contínua com o trabalho de testes e contratos seguido do teste de carga reduzido](figuras/07-esteira-trabalhos.svg)

As regras de dependência que o primeiro trabalho verifica são as da visão de componentes.

![Visão de componentes do serviço de matrícula com as dependências permitidas e as proibidas](figuras/componentes-servico.svg)

## Conceitos e onde estão no código

Fowler, Humble e Farley descrevem a integração contínua como a prática em que cada alteração do código é integrada à linha principal e verificada por uma compilação e por testes automáticos. Com essa prática um defeito aparece pouco depois de ser introduzido. Nesta etapa a esteira é escrita para o GitHub Actions no arquivo `.github/workflows/ci.yml`.

### Esteira versionada e função de adequação acionada

Para Humble e Farley, a esteira versionada é a definição da esteira guardada no próprio repositório. Com a definição no repositório, a regra de verificação muda junto com o código e fica registrada no mesmo histórico. Ford, Parsons e Kua chamam de função de adequação acionada a verificação executada quando um evento acontece. O evento desta esteira é o envio de uma alteração para a *branch* `main` ou a abertura de um *pull request*.

[`ci.yml`](../../.github/workflows/ci.yml#L5-L10)

```yaml
name: Integração contínua

on:
  push:
    branches: [main]
  pull_request:
```

### Primeiro trabalho com testes e contratos de dependência

O primeiro trabalho instala o projeto e executa `pytest` e `lint-imports`, que são os mesmos comandos usados localmente em todas as etapas anteriores. A esteira executa esses comandos em toda alteração enviada ao repositório.

[`ci.yml`](../../.github/workflows/ci.yml#L13-L27)

```yaml
  testes-e-fronteiras:
    name: Testes e fronteiras entre módulos
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with:
          python-version: "3.12"
          cache: pip
      - name: Instala as dependências
        run: pip install -e ".[dev]"
      - name: Executa os testes automatizados
        run: pytest -v
      - name: Verifica os contratos de dependência entre módulos
        run: lint-imports
```

### Dependência entre trabalhos e teste de carga reduzido

A chave `needs` faz o segundo trabalho esperar o primeiro, o que impede medir o desempenho de um código já reprovado nos testes ou nos contratos. O segundo trabalho executa o script do teste de carga em modo curto com 50 sessões por 15 segundos. O código de saída do script decide o resultado do trabalho. A condição `if: always()` guarda as estatísticas como artefato da execução mesmo quando o teste reprova.

[`ci.yml`](../../.github/workflows/ci.yml#L29-L48)

```yaml
  carga-reduzida:
    name: Teste de carga reduzido
    needs: testes-e-fronteiras
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with:
          python-version: "3.12"
          cache: pip
      - name: Instala as dependências
        run: pip install -e ".[dev]"
      - name: Executa o teste de carga em modo curto
        run: scripts/teste-carga.sh curto
      - name: Guarda as estatísticas da execução
        if: always()
        uses: actions/upload-artifact@v4
        with:
          name: resultado-teste-carga
          path: carga/resultados/execucao-*
```

### Governança automática da arquitetura

Ford, Parsons e Kua chamam de governança automática da arquitetura o uso das funções de adequação na esteira para detectar o desvio da arquitetura no momento em que ele é introduzido. A tabela de rastreabilidade passou a registrar que a esteira executa todas as verificações automáticas da tabela.

[`rastreabilidade.md`](../../docs/rastreabilidade.md#L3)

```markdown
A tabela liga cada cenário de qualidade de `docs/cenarios-qualidade.md` às decisões que respondem a ele, aos elementos de código que realizam essas decisões e à verificação que confirma o resultado. Uma linha com verificação pendente indica uma decisão ainda sem evidência automática. Todas as verificações automáticas da tabela, inclusive o teste de carga em modo curto, são executadas pela esteira de integração contínua definida em `.github/workflows/ci.yml` a cada alteração do código.
```

O `act` executa a esteira localmente ao reproduzir os trabalhos do GitHub Actions em contêineres Docker. A opção `--artifact-server-path` cria o servidor local que recebe o artefato do teste de carga.

```bash
act push -P ubuntu-latest=catthehacker/ubuntu:act-latest --artifact-server-path /tmp/artefatos
```

## Artefatos ligados

A esteira executa as verificações listadas na [tabela de rastreabilidade](../rastreabilidade.md). Os contratos de dependência realizam o [registro de decisão](../adr/0001-estilo-interno-monolito-modular.md), os testes cobrem as [táticas de desempenho](../taticas-desempenho.md) e o teste de carga verifica o cenário de desempenho de [cenarios-qualidade.md](../cenarios-qualidade.md). Em relação à marca anterior, esta etapa acrescenta o arquivo da esteira com a seção "Esteira de integração contínua" do [README](../../README.md) e uma frase na tabela de rastreabilidade.

## Verificação da etapa

A conferência executou localmente o comando documentado para a esteira, porque o repositório ainda não tinha remoto nesta etapa. Essa execução encontrou o defeito registrado na tabela.

| Item conferido | Resultado nesta marca |
| --- | --- |
| O primeiro trabalho executa os mesmos comandos usados localmente | Conferido com `pytest -v` e `lint-imports` |
| O teste de carga não começa quando os testes ou os contratos falham | Conferido pela chave `needs` |
| As estatísticas ficam guardadas quando o teste de carga reprova | Conferido pela condição `if: always()` |
| O comando documentado para executar a esteira localmente funciona | Corrigido. A primeira execução falhou no envio do artefato por falta da variável `ACTIONS_RUNTIME_TOKEN`, e o comando passou a incluir a opção `--artifact-server-path` |
| A esteira executa num servidor remoto | Pendente nesta marca até a criação do repositório remoto |

O teste de carga reduzido com 50 sessões detecta regressões grandes de desempenho sem provar o requisito de 5.800 sessões simultâneas. Os contratos de dependência detectam só as violações que as regras descrevem.

## Referências

- Martin Fowler. *Continuous Integration*. martinfowler.com, 2006.
- Jez Humble e David Farley. *Continuous Delivery*. Addison-Wesley, 2010.
- Neal Ford, Rebecca Parsons e Patrick Kua. *Building Evolutionary Architectures*. O'Reilly, 2017.
