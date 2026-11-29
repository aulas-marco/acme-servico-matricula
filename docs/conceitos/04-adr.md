# O registro de decisão do estilo interno e a rastreabilidade até o código

> **Repositório do projeto:** https://github.com/aulas-marco/acme-servico-matricula. O estado do código ao fim desta etapa está na marca `04-adr`. Para obtê-lo, execute `git clone https://github.com/aulas-marco/acme-servico-matricula.git`, entre na pasta `acme-servico-matricula` e execute `git checkout 04-adr`.

## Pergunta de arquitetura

Por que o serviço de matrícula é um monolito modular, quais alternativas foram descartadas e como localizar o código e a verificação de cada decisão a partir de um cenário de qualidade?

## Contexto em diagrama

O serviço de matrícula é um dos contêineres da solução ACME e fica entre o *gateway* de APIs e a camada anticorrupção diante do núcleo COBOL.

![Visão de contêineres da solução ACME com o serviço de matrícula em destaque](figuras/solucao-conteineres.svg)

O recorte desta etapa é a decisão sobre o estilo interno do serviço. O registro compara o monolito modular escolhido com três opções descartadas e informa o motivo de cada descarte.

![Estilo interno do serviço com o monolito modular escolhido e as três opções descartadas](figuras/04-adr-opcoes.svg)

A visão de componentes é a mesma da etapa anterior. Esta etapa registra a decisão que a visão representa e acrescenta um teste que confirma que o pacote contém só os três módulos decididos.

![Visão de componentes do serviço de matrícula com as dependências permitidas e as proibidas](figuras/componentes-servico.svg)

## Conceitos e onde estão no código

Cada conceito desta etapa tem a definição, o trecho do registro de decisão, do código ou do teste que o realiza e o comando que confirma o resultado.

### Registro de decisão arquitetural

Michael Nygard propôs o registro de decisão arquitetural como um documento curto por decisão. O registro tem título e as seções de situação, contexto, decisão e consequências. A situação indica se a decisão está proposta, aceita ou substituída. O contexto do registro deste projeto parte dos dois cenários de qualidade e marca como suposição o tamanho da equipe, que não consta do enunciado.

[`0001-estilo-interno-monolito-modular.md`](../../docs/adr/0001-estilo-interno-monolito-modular.md#L9-L15)

```markdown
## Contexto

O serviço de matrícula é um contêiner da solução ACME e precisa atender dois requisitos de qualidade descritos em `docs/cenarios-qualidade.md`. O primeiro é confirmar a matrícula em até 4 segundos para 95% das requisições, com 5.800 sessões simultâneas na abertura do período. O segundo é ficar disponível em 99,9% do tempo da janela de matrícula, inclusive quando o núcleo acadêmico fica lento ou indisponível.

O serviço tem três responsabilidades com regras e ritmos de mudança diferentes. A oferta de turmas muda a cada período letivo, enquanto as regras de elegibilidade mudam por decisão da Pró-Reitoria de Graduação. A confirmação da matrícula concentra a carga do pico e depende da oferta e da elegibilidade. A elegibilidade depende do núcleo acadêmico, consultado pela camada anticorrupção por meio de uma chamada que consome a maior parte do orçamento de 4 segundos da confirmação.

O tamanho da equipe que mantém o serviço não consta do enunciado. Esta decisão supõe uma única equipe responsável pelos três módulos, situação em que cada unidade implantável a mais acrescenta esteira, monitoramento e plano de capacidade próprios a cargo das mesmas pessoas.
```

A seção de decisão descreve o estilo escolhido e a forma de verificar as fronteiras sem entrar em detalhe de implementação.

[`0001-estilo-interno-monolito-modular.md`](../../docs/adr/0001-estilo-interno-monolito-modular.md#L17-L19)

```markdown
## Decisão

O serviço de matrícula é implementado como um monolito modular, isto é, uma única unidade implantável dividida em módulos com fronteiras explícitas. Os módulos são oferta, elegibilidade e matrícula. Cada módulo publica um contrato e os demais módulos dependem apenas desse contrato. A matrícula depende da oferta e da elegibilidade, que não dependem uma da outra. As fronteiras são verificadas automaticamente por contratos de dependência entre módulos, executados a cada alteração do código.
```

### Opções descartadas e *trade-off*

O formato de Nygard não tem seção para as alternativas rejeitadas. Este repositório acrescentou a seção de opções descartadas para registrar cada alternativa com o motivo do descarte. Richards e Ford chamam de *trade-off* a escolha em que o ganho numa característica implica perda em outra. Cada motivo de descarte abaixo se apoia num cenário de qualidade ou na falta de verificação das fronteiras.

[`0001-estilo-interno-monolito-modular.md`](../../docs/adr/0001-estilo-interno-monolito-modular.md#L21-L27)

```markdown
## Opções descartadas

| Opção | Motivo do descarte |
| --- | --- |
| Monolito em camadas técnicas, com apresentação, negócio e dados, sem fronteiras entre as responsabilidades | As regras de oferta, de elegibilidade e de matrícula ficariam misturadas na mesma camada de negócio, sem verificação que impeça o acoplamento. A extração futura de uma responsabilidade exigiria reescrita |
| Três microsserviços, um por responsabilidade, cada um com implantação e dados próprios | A confirmação passaria a fazer duas chamadas de rede adicionais dentro do orçamento de 4 segundos, já consumido em grande parte pela chamada ao núcleo. A equipe teria três unidades para implantar, monitorar e dimensionar para o pico |
| Separar apenas a confirmação da matrícula em serviço próprio, mantendo oferta e elegibilidade juntas | Resolve a escala independente da confirmação, mas mantém a chamada de rede entre a confirmação e a elegibilidade no caminho crítico. A escala independente pode ser obtida depois, extraindo o módulo de matrícula, porque a fronteira já está verificada |
```

### Consequências

Para Nygard, as consequências registram o que a decisão permite e o que ela custa. Um registro sem custo declarado não permite reavaliar a decisão quando o contexto mudar. O monolito modular ganha em latência e em simplicidade de operação à custa da escala independente por módulo. O estado em memória impede o atendimento do cenário de falha de uma instância.

[`0001-estilo-interno-monolito-modular.md`](../../docs/adr/0001-estilo-interno-monolito-modular.md#L29-L35)

```markdown
## Consequências

- As chamadas entre módulos acontecem no mesmo processo e não têm latência de rede. O orçamento de 4 segundos fica disponível para a chamada ao núcleo e para as táticas de desempenho.
- O serviço escala como uma unidade. O pico de matrícula exige mais instâncias do serviço inteiro, inclusive do módulo de oferta, que tem carga menor.
- Para que várias instâncias atendam juntas, o estado das matrículas precisa sair da memória do processo para um armazenamento compartilhado. Este repositório mantém o estado em memória, o que impede o cenário de falha de uma instância.
- Os contratos de dependência entre módulos passam a ser função de adequação da arquitetura. Uma importação que atravesse a fronteira quebra a verificação antes da integração do código.
- A extração de um módulo para serviço próprio continua possível, porque o contrato publicado de cada módulo já define a interface que viraria a interface remota.
```

### Decisão realizada no código

A decisão aparece no código na raiz de composição. A função `criar_aplicacao` cria os três módulos no mesmo processo e entrega a oferta e a elegibilidade à matrícula, de modo que as chamadas entre módulos são chamadas de função sem rede.

[`criar_aplicacao`, em `principal.py`](../../src/servico_matricula/principal.py#L35-L37)

```python
    oferta = CatalogoOferta(gerar_turmas(), latencia_leitura_s=latencia_oferta_s)
    elegibilidade = ServicoElegibilidade(FachadaNucleoSimulada(latencia_s=latencia_nucleo_s))
    matricula = ServicoMatricula(oferta, elegibilidade, RepositorioMatriculas())
```

### Função de adequação da decisão

Ford, Parsons e Kua definem função de adequação como uma verificação automática de que o código continua de acordo com uma característica da arquitetura. Os contratos de dependência da etapa anterior verificam as fronteiras entre os módulos. Esta etapa acrescenta dois testes que verificam a própria decisão, um para o contrato publicado por cada módulo e outro para a ausência de pacotes fora dos três decididos.

[`test_arquitetura.py`](../../tests/test_arquitetura.py#L8-L19)

```python
MODULOS = ("oferta", "elegibilidade", "matricula")


def test_cada_modulo_publica_um_contrato():
    for modulo in MODULOS:
        assert (RAIZ / modulo / "contrato.py").is_file(), f"{modulo} sem contrato.py"


def test_nao_ha_modulos_fora_da_decisao_registrada():
    pacotes = {p.name for p in RAIZ.iterdir() if (p / "__init__.py").is_file()}

    assert pacotes == set(MODULOS)
```

A criação de um quarto pacote em `src/servico_matricula/` sem um registro de decisão novo faz o segundo teste reprovar a alteração antes da integração do código.

```bash
pytest tests/test_arquitetura.py -v
lint-imports
```

### Rastreabilidade

Neste repositório, rastreabilidade é a ligação de cada cenário de qualidade à decisão que responde a ele, ao elemento de código que realiza a decisão e à verificação que confirma o resultado. A tabela abaixo é a primeira versão dessa ligação. A palavra "Pendente" na última coluna marca a decisão que ainda não tem evidência automática.

[`rastreabilidade.md`](../../docs/rastreabilidade.md#L5-L11)

```markdown
| Cenário | Decisão | Código | Verificação |
| --- | --- | --- | --- |
| Desempenho na abertura da matrícula | Monolito modular, com chamadas entre módulos no mesmo processo ([registro de decisão](adr/0001-estilo-interno-monolito-modular.md)) | `src/servico_matricula/principal.py`, que compõe os três módulos num único processo | Pendente: teste de carga com a meta de 4 segundos no percentil 95 |
| Desempenho na abertura da matrícula | Fronteiras explícitas entre oferta, elegibilidade e matrícula, para permitir a extração futura do módulo de matrícula ([registro de decisão](adr/0001-estilo-interno-monolito-modular.md)) | `contrato.py` de cada módulo em `src/servico_matricula/` | Contratos de dependência do `pyproject.toml`, verificados pelo `lint-imports`, e `tests/test_arquitetura.py` |
| Disponibilidade com o núcleo acadêmico degradado | Acesso ao núcleo apenas pela fachada da camada anticorrupção | `src/servico_matricula/elegibilidade/fachada_nucleo.py` | Contrato de dependência que proíbe acesso direto ao banco do núcleo |
| Disponibilidade com a falha de uma instância do serviço | Nenhuma decisão registrada | Estado em memória, que impede mais de uma instância | Pendente |
| Confirmação repetida pelo aluno | Recusa de segunda matrícula do mesmo aluno na mesma turma | `src/servico_matricula/matricula/servico.py` | `tests/test_matricula.py` |
```

O teste de carga do cenário de desempenho é a primeira verificação pendente e entra na etapa `06-teste-de-carga`. A segunda pendência é o cenário de falha de uma instância, que não tem decisão registrada.

## Artefatos ligados

O contexto do [registro de decisão](../adr/0001-estilo-interno-monolito-modular.md) parte dos cenários de desempenho e de disponibilidade descritos em [cenarios-qualidade.md](../cenarios-qualidade.md). A [tabela de rastreabilidade](../rastreabilidade.md) liga esses cenários ao registro, ao código dos módulos e às verificações. Em relação à marca anterior, esta etapa acrescenta o registro de decisão e a tabela de rastreabilidade. Ela acrescenta também o teste de arquitetura e duas linhas no [README](../../README.md).

## Verificação da etapa

A conferência do registro de decisão procura afirmação sem fonte, porque um texto que justifica bem a decisão escolhida pode conter um fato que ninguém confirmou.

| Item conferido | Resultado nesta marca |
| --- | --- |
| Os números do contexto vêm dos cenários e do enunciado | Conferido para 4 segundos, 95% das requisições, 5.800 sessões e 99,9% |
| Toda afirmação do contexto tem fonte ou está marcada como suposição | Corrigido. A primeira versão afirmava que a equipe do serviço é pequena, e a frase passou a ser a suposição explícita de uma única equipe responsável pelos três módulos |
| O motivo de cada descarte se apoia num cenário de qualidade | Conferido no orçamento de 4 segundos e na falta de verificação das fronteiras |
| As consequências declaram custos | Conferido com a escala do serviço como unidade e o estado em memória numa única instância |
| Cada linha da rastreabilidade aponta um arquivo que existe | Conferido nas cinco linhas |
| `pytest` e `lint-imports` terminam sem falha | Conferido com 20 testes aprovados e três contratos mantidos |

A suposição sobre a equipe sustenta o descarte das opções com mais de uma unidade implantável. Se a ACME informar equipes separadas por módulo, o registro precisa ser revisto.

## Referências

- Michael Nygard. *Documenting Architecture Decisions*. Relevance, 2011.
- Mark Richards e Neal Ford. *Fundamentals of Software Architecture*. O'Reilly, 2020.
- Neal Ford, Rebecca Parsons e Patrick Kua. *Building Evolutionary Architectures*. O'Reilly, 2017.
