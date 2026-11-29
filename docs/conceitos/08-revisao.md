# Revisão de ponta a ponta do serviço de matrícula

> **Repositório do projeto:** https://github.com/aulas-marco/acme-servico-matricula. O estado do código ao fim desta etapa está na marca `08-revisao`. Para obtê-lo, execute `git clone https://github.com/aulas-marco/acme-servico-matricula.git`, entre na pasta `acme-servico-matricula` e execute `git checkout 08-revisao`.

## Pergunta de arquitetura

O serviço de matrícula construído nas etapas anteriores atende os cenários de qualidade que motivaram cada decisão? Que evidência sustenta a resposta para cada cenário?

## Contexto em diagrama

O serviço de matrícula é um dos contêineres da solução ACME e fica entre o *gateway* de APIs e a camada anticorrupção diante do núcleo COBOL. Esta etapa revisa o contêiner inteiro e acrescenta ao repositório o modelo C4 como código com as visões de contexto, de contêineres e de componentes.

![Visão de contêineres da solução ACME com o serviço de matrícula em destaque](figuras/solucao-conteineres.svg)

O recorte desta etapa coloca os achados da revisão sobre a visão de componentes. A elegibilidade recebeu o tempo limite de 2 segundos na chamada ao núcleo acadêmico, enquanto o registro de idempotência da matrícula continua sem limite de memória. O estado das matrículas em memória mantém o serviço numa única instância. O quadro à direita resume o teste de carga com 5.800 sessões que reprovou a função de adequação.

![Achados da revisão sobre a visão de componentes com o resultado do teste de carga completo](figuras/08-revisao-achados.svg)

A visão de componentes sem os achados é a das etapas anteriores. O modelo C4 como código declara as mesmas dependências entre os módulos.

![Visão de componentes do serviço de matrícula com as dependências permitidas e as proibidas](figuras/componentes-servico.svg)

## Conceitos e onde estão no código

Cada conceito desta etapa tem a definição, o trecho do código, do modelo ou do relatório que o realiza e o comando que confirma o resultado.

### Revisão de ponta a ponta e método de conferência

A revisão de ponta a ponta percorre cada cenário de qualidade em busca do código que o realiza e da verificação que o confirma. Um cenário sem código que o realize fica sem sustentação mesmo que todos os testes passem. O documento de revisão registra as quatro verificações aplicadas a cada artefato antes do registro no Git.

[`revisao.md`](../../docs/revisao.md#L5-L12)

```markdown
## Método de conferência

Cada artefato passou por quatro verificações antes do registro:

1. Comparação de todo número de requisito com `docs/enunciado.md`.
2. Execução de `pytest` e de `lint-imports`, com exigência de nenhuma falha nos dois.
3. Execução da ferramenta que dá evidência objetiva do artefato, como o teste de carga para o cenário de desempenho e o validador do Structurizr para o modelo C4.
4. Releitura do texto em busca de afirmação sem fonte, que passa a ser marcada como suposição ou é retirada.
```

O mesmo documento reúne os seis defeitos corrigidos durante a construção, com a forma como cada um foi encontrado. Os achados da revisão final estão na tabela de verificação desta página.

### Tempo limite na chamada ao núcleo

A revisão do cenário de disponibilidade com o núcleo degradado não encontrou nenhuma tática no código. Um núcleo lento prendia o pedido e o trabalhador da fila até a resposta chegar. Michael Nygard descreve o tempo limite como a tática em que a chamada a um sistema externo tem prazo máximo de espera, de modo que a falha volta rápido sem prender o pedido e o recurso que o atende.

O contrato da elegibilidade ganhou a exceção que representa a falta de resposta do núcleo dentro do prazo.

[`NucleoIndisponivel`, em `elegibilidade/contrato.py`](../../src/servico_matricula/elegibilidade/contrato.py#L13-L14)

```python
class NucleoIndisponivel(Exception):
    """O núcleo acadêmico não respondeu dentro do tempo limite."""
```

O verificador recebe o tempo limite no construtor com padrão de 2 segundos e envolve a chamada à fachada com `asyncio.wait_for`. Quando o prazo acaba, a espera é cancelada e o verificador levanta `NucleoIndisponivel`.

[`ServicoElegibilidade`, em `elegibilidade/verificador.py`](../../src/servico_matricula/elegibilidade/verificador.py#L12-L27)

```python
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
```

A rota traduz a exceção no código HTTP 503 com o cabeçalho `Retry-After` de 5 segundos e com a orientação de repetir o pedido com a mesma chave. Com o prazo de 2 segundos a resposta do cenário de núcleo degradado fica dentro dos 4 segundos do cenário de desempenho.

[`criar_rotas.confirmar_matricula`, em `matricula/api.py`](../../src/servico_matricula/matricula/api.py#L49-L54)

```python
        except NucleoIndisponivel:
            raise HTTPException(
                503,
                "Núcleo acadêmico indisponível no momento. Repita o pedido com a mesma chave.",
                headers={"Retry-After": "5"},
            )
```

A raiz de composição lê o prazo da variável de ambiente `ACME_TEMPO_LIMITE_NUCLEO_MS` e o entrega ao verificador.

[`criar_aplicacao`, em `principal.py`](../../src/servico_matricula/principal.py#L46-L53)

```python
    if tempo_limite_nucleo_s is None:
        tempo_limite_nucleo_s = _inteiro_do_ambiente("ACME_TEMPO_LIMITE_NUCLEO_MS", 2000) / 1000

    catalogo = CatalogoOferta(gerar_turmas(), latencia_leitura_s=latencia_oferta_s)
    oferta = CacheOferta(catalogo, validade_s=60.0)
    elegibilidade = ServicoElegibilidade(
        FachadaNucleoSimulada(latencia_s=latencia_nucleo_s), tempo_limite_s=tempo_limite_nucleo_s
    )
```

Os testes do núcleo lento simulam uma fachada mais lenta que o prazo. O teste da elegibilidade confere que o verificador levanta a exceção. O teste da interface HTTP abaixo confere que o pedido recebe 503 em menos de meio segundo enquanto a consulta de turmas continua respondendo.

[`test_nucleo_lento_devolve_503_dentro_do_tempo_limite`, em `tests/test_api.py`](../../tests/test_api.py#L72-L87)

```python
def test_nucleo_lento_devolve_503_dentro_do_tempo_limite():
    import time

    aplicacao = criar_aplicacao(latencia_nucleo_s=1.0, latencia_oferta_s=0, tempo_limite_nucleo_s=0.1)
    with TestClient(aplicacao) as cliente:
        inicio = time.monotonic()
        resposta = cliente.post(
            "/matriculas", json={"matricula_aluno": "000002", "codigo_turma": "ES1-T01"}
        )
        duracao = time.monotonic() - inicio

    assert resposta.status_code == 503
    assert resposta.headers["Retry-After"] == "5"
    assert duracao < 0.5
    with TestClient(aplicacao) as cliente:
        assert cliente.get("/ofertas/ES1-T01").status_code == 200
```

```bash
pytest tests/test_elegibilidade.py tests/test_api.py -v
```

### Recusas contadas à parte no teste de carga

As recusas por regra de negócio por turma lotada ou por aluno inelegível respondem mais depressa que uma confirmação completa. Como essas respostas entram no percentil 95 da confirmação, o teste de carga passou a registrar cada recusa num evento próprio do tipo `RECUSA` para que a proporção apareça no relatório.

[`SessaoDeAluno.confirmar_matricula`, em `carga/locustfile.py`](../../carga/locustfile.py#L59-L70)

```python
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
```

[`verificar_meta`, em `carga/locustfile.py`](../../carga/locustfile.py#L87-L95)

```python
    recusas = sum(
        environment.stats.get(f"HTTP {codigo}", "RECUSA").num_requests
        for codigo in RECUSAS_DE_NEGOCIO
    )
    print(
        f"Recusas por regra de negócio entre as confirmações: {recusas} "
        f"({recusas / estatistica.num_requests:.1%})"
    )
    taxa_falhas = estatistica.num_failures / estatistica.num_requests
```

O cálculo do percentil apenas sobre as confirmações aceitas ficou registrado como pendência no documento de revisão.

### Modelo C4 como código

Simon Brown propõe o modelo C4 como código, em que o modelo de arquitetura é escrito em texto e dele saem as visões de contexto, de contêineres e de componentes. O texto pode ser validado por ferramenta e versionado junto com o código. Neste repositório o modelo usa a linguagem Structurizr DSL. O contêiner do serviço de matrícula declara os quatro componentes com o arquivo ou a pasta de cada um.

[`workspace.dsl`](../../docs/c4/workspace.dsl#L18-L23)

```text
            matricula = container "Serviço de matrícula" "Publica as turmas, verifica a elegibilidade e confirma a matrícula" "Python 3.12, FastAPI" {
                principal = component "Raiz de composição" "Cria os módulos, liga os contratos e publica as rotas HTTP" "principal.py"
                moduloMatricula = component "Módulo de matrícula" "Confirma a inscrição com fila limitada e chave de idempotência" "matricula/"
                moduloOferta = component "Módulo de oferta" "Turmas ofertadas, cache da descrição e controle de vagas" "oferta/"
                moduloElegibilidade = component "Módulo de elegibilidade" "Situação do aluno e pré-requisitos, com tempo limite na chamada ao núcleo" "elegibilidade/"
            }
```

As dependências entre os componentes do modelo são as mesmas que os contratos de dependência do `pyproject.toml` verificam no código. Como o modelo e o código ficam no mesmo histórico, a revisão de cada alteração mostra a divergência entre os dois.

[`workspace.dsl`](../../docs/c4/workspace.dsl#L39-L45)

```text
        academico.gateway -> academico.matricula.principal "Encaminha as requisições HTTP" "HTTPS, JSON"
        academico.matricula.principal -> academico.matricula.moduloMatricula "Publica as rotas de matrícula"
        academico.matricula.principal -> academico.matricula.moduloOferta "Publica as rotas de oferta"
        academico.matricula.principal -> academico.matricula.moduloElegibilidade "Cria o verificador e liga a fachada do núcleo"
        academico.matricula.moduloMatricula -> academico.matricula.moduloOferta "Obtém a turma e reserva a vaga" "contrato de oferta"
        academico.matricula.moduloMatricula -> academico.matricula.moduloElegibilidade "Verifica a elegibilidade do aluno" "contrato de elegibilidade"
        academico.matricula.moduloElegibilidade -> academico.acl "Consulta a situação acadêmica" "HTTPS, JSON"
```

A esteira ganhou um terceiro trabalho, que valida o modelo a cada alteração do código.

[`ci.yml`](../../.github/workflows/ci.yml#L51-L57)

```yaml
  modelo-c4:
    name: Validação do modelo C4
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - name: Valida o modelo em Structurizr DSL
        run: docker run --rm -v "$PWD/docs/c4:/w" structurizr/structurizr validate -workspace /w/workspace.dsl
```

```bash
docker run --rm -v "$PWD/docs/c4:/w" structurizr/structurizr validate -workspace /w/workspace.dsl
```

### Evidência de um cenário

A evidência de um cenário é o resultado de uma verificação executada na condição descrita pelo cenário. Uma meta atingida com carga menor que a do estímulo é evidência apenas para aquela carga. Pela definição de medida da resposta de Bass, Clements e Kazman, o cenário de desempenho só tem evidência com as 5.800 sessões. A execução completa durou 10 minutos e reprovou a função de adequação, conforme as últimas linhas do relatório.

[`exemplo-completo-terminal.txt`](../../carga/resultados/exemplo-completo-terminal.txt#L27-L29)

```text
Recusas por regra de negócio entre as confirmações: 298662 (42.7%)
Confirmações: 698968 | percentil 95: 6500 ms (meta: 4000 ms) | falhas: 55.55% (limite: 0.10%)
FUNÇÃO DE ADEQUAÇÃO REPROVADA: percentil 95 acima da meta e taxa de falhas acima do limite
```

O relatório completo também mostra que todas as falhas foram respostas com o código HTTP 503.

```bash
scripts/teste-carga.sh completo
echo $?
```

## Artefatos ligados

A revisão está em [revisao.md](../revisao.md) com o método de conferência, as correções feitas durante a construção e os achados da revisão final. A [tabela de rastreabilidade](../rastreabilidade.md) ganhou a linha do tempo limite para o cenário de núcleo degradado. O [registro de decisão](../adr/0001-estilo-interno-monolito-modular.md) continua válido. Em relação à marca anterior, esta etapa acrescenta o tempo limite com os dois testes do núcleo lento e a contagem das recusas no teste de carga. Ela acrescenta também o modelo C4 em [workspace.dsl](../c4/workspace.dsl) com o terceiro trabalho da esteira e o relatório do teste de carga completo.

## Verificação da etapa

A tabela de correções de [revisao.md](../revisao.md) reúne os seis defeitos encontrados durante a construção, cada um encontrado por uma técnica diferente de conferência. A revisão final acrescentou os achados abaixo.

| Achado | Situação nesta marca |
| --- | --- |
| O cenário de disponibilidade com o núcleo degradado não tinha nenhuma tática no código | Corrigido com o tempo limite de 2 segundos e a resposta 503, coberto por dois testes |
| As recusas por regra de negócio respondem mais depressa que uma confirmação completa e entram no percentil 95 | Tratado em parte com a contagem das recusas à parte. O cálculo do percentil apenas sobre as confirmações aceitas está pendente |
| O cenário de desempenho não tinha execução com 5.800 sessões | Executado e reprovado com percentil 95 de 6.500 milissegundos contra a meta de 4.000 e 55,55% de falhas com o código HTTP 503 contra o limite de 0,1% |
| O estado das matrículas e o registro de idempotência ficam na memória de uma única instância | Limitação registrada nas consequências do registro de decisão |
| O registro de idempotência cresce sem limite durante a vida do processo | Pendente |
| A base do percentual de 99,9% de disponibilidade não está definida | Pendente nos pontos em aberto dos cenários |
| `pytest` e `lint-imports` terminam sem falha | Conferido com 33 testes aprovados e três contratos mantidos |

Na execução completa as recusas por regra de negócio foram 42,7% das confirmações. O gerador de carga e o serviço rodaram na mesma máquina e disputaram o mesmo processador. O relatório não separa a recusa por fila cheia da recusa por tempo limite do núcleo, porque as duas devolvem o código 503. O cenário de desempenho continua sem atendimento até que a causa das recusas seja identificada e uma nova execução aprove a função de adequação.

## Referências

- Michael Nygard. *Release It!* 2ª edição. Pragmatic Bookshelf, 2018.
- Simon Brown. *The C4 model for visualising software architecture*. Disponível em c4model.com.
- Len Bass, Paul Clements e Rick Kazman. *Software Architecture in Practice*. 4ª edição. Addison-Wesley, 2021.
