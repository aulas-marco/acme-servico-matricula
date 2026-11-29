# Táticas de desempenho para o pico de matrícula

> **Repositório do projeto:** https://github.com/aulas-marco/acme-servico-matricula. O estado do código ao fim desta etapa está na marca `05-taticas`. Para obtê-lo, execute `git clone https://github.com/aulas-marco/acme-servico-matricula.git`, entre na pasta `acme-servico-matricula` e execute `git checkout 05-taticas`.

## Pergunta de arquitetura

Que decisões de projeto permitem ao serviço de matrícula atender 5.800 sessões simultâneas na abertura da matrícula sem esgotar o núcleo acadêmico? Que custo cada decisão impõe ao aluno e à operação?

## Contexto em diagrama

O serviço de matrícula é um dos contêineres da solução ACME e fica entre o *gateway* de APIs e a camada anticorrupção diante do núcleo COBOL. O pico chega pelo *gateway*, enquanto a confirmação depende da chamada ao núcleo pela camada anticorrupção.

![Visão de contêineres da solução ACME com o serviço de matrícula em destaque](figuras/solucao-conteineres.svg)

O recorte desta etapa são os módulos que recebem as táticas. A fila e a idempotência ficam no módulo de matrícula, enquanto o cache da descrição das turmas fica no módulo de oferta. A fila limita a 32 o número de chamadas simultâneas que seguem para o núcleo acadêmico.

![Táticas de desempenho na visão de componentes com a fila, a idempotência e o cache em destaque](figuras/05-taticas-componentes.svg)

## Conceitos e onde estão no código

Bass, Clements e Kazman definem tática como uma decisão de projeto que influencia a resposta de um sistema a um estímulo de qualidade. O catálogo de táticas de desempenho desses autores separa as táticas que controlam a demanda por recursos das táticas que gerenciam os recursos disponíveis. Cada tática abaixo tem a definição, o trecho de código que a realiza e o comando que mostra o comportamento.

### Limitar o tamanho da fila e escalonar recursos

O pico chega mais rápido do que o núcleo acadêmico consegue atender. O incidente de maior duração da ACME na abertura da matrícula durou 260 minutos e começou quando o monitor CICS atingiu o limite de tarefas concorrentes. Um serviço que repassa todos os pedidos ao núcleo no mesmo instante reproduz esse esgotamento. As táticas de limitar o tamanho das filas e de escalonar recursos colocam os pedidos numa fila com capacidade máxima e entregam os pedidos a um número fixo de trabalhadores.

O construtor da fila recebe os dois parâmetros da tática. O número de trabalhadores tem padrão 32 e a capacidade da fila tem padrão 2.000.

[`FilaConfirmacao.__init__`, em `matricula/fila.py`](../../src/servico_matricula/matricula/fila.py#L28-L33)

```python
    def __init__(self, servico: ServicoMatricula, trabalhadores: int = 32, capacidade: int = 2000):
        self._servico = servico
        self._quantidade_trabalhadores = trabalhadores
        self._capacidade = capacidade
        self._fila: asyncio.Queue[_Item] | None = None
        self._tarefas: list[asyncio.Task] = []
```

Cada trabalhador retira um pedido da fila, chama a confirmação e devolve o resultado a quem submeteu o pedido. Como existem só 32 trabalhadores, o núcleo recebe no máximo 32 chamadas simultâneas qualquer que seja o número de alunos.

[`FilaConfirmacao._trabalhar`, em `matricula/fila.py`](../../src/servico_matricula/matricula/fila.py#L61-L70)

```python
    async def _trabalhar(self) -> None:
        assert self._fila is not None
        while True:
            item = await self._fila.get()
            try:
                item.resultado.set_result(await self._servico.confirmar(item.pedido))
            except Exception as erro:  # a recusa volta para quem submeteu o pedido
                item.resultado.set_exception(erro)
            finally:
                self._fila.task_done()
```

Quando a fila está cheia, a chamada `put_nowait` falha e o pedido é recusado na hora com a exceção `FilaCheia`. A espera sem limite faria o tempo de resposta crescer junto com a fila e comprometeria a meta de 4 segundos para todos os alunos.

[`FilaConfirmacao.submeter`, em `matricula/fila.py`](../../src/servico_matricula/matricula/fila.py#L50-L59)

```python
    async def submeter(self, pedido: PedidoMatricula) -> ComprovanteMatricula:
        """Coloca o pedido na fila e aguarda a confirmação feita por um trabalhador."""
        if self._fila is None:
            raise RuntimeError("Fila não iniciada")
        item = _Item(pedido)
        try:
            self._fila.put_nowait(item)
        except asyncio.QueueFull:
            raise FilaCheia("Fila de confirmação cheia") from None
        return await item.resultado
```

A rota traduz a fila cheia no código HTTP 503 com o cabeçalho `Retry-After` de 1 segundo e com a orientação de repetir o pedido com a mesma chave. O custo declarado da tática é que parte dos alunos recebe a orientação de repetir o pedido. O tempo de espera na fila também entra nos 4 segundos da meta.

[`criar_rotas.confirmar_matricula`, em `matricula/api.py`](../../src/servico_matricula/matricula/api.py#L48-L53)

```python
        except FilaCheia:
            raise HTTPException(
                503,
                "Muitos pedidos neste momento. Repita o pedido com a mesma chave.",
                headers={"Retry-After": "1"},
            )
```

O teste da fila submete 40 pedidos a 4 trabalhadores e confere que a concorrência máxima observada no serviço é 4. Outro teste confere a recusa imediata quando a fila está cheia.

```bash
pytest tests/test_fila_confirmacao.py -v
```

No método ATAM de Kazman, Klein e Clements, o número de trabalhadores é um ponto de compromisso porque o mesmo parâmetro afeta dois atributos. Poucos trabalhadores protegem o núcleo à custa de uma fila mais longa. Muitos trabalhadores encurtam a fila e aumentam a pressão sobre o núcleo, por isso o padrão de 32 é uma suposição que o teste de carga e a equipe do núcleo precisam confirmar.

### Idempotência como condição da fila

Uma operação é idempotente quando produz o mesmo resultado ao ser repetida. A recusa por fila cheia só é aceitável quando o aluno pode repetir o pedido com segurança. Sob carga o portal também reenvia pedidos que expiraram, além dos cliques repetidos do aluno. Sem proteção, cada reenvio ocuparia a fila e poderia reservar uma segunda vaga para o mesmo pedido. A idempotência não consta do catálogo de táticas de desempenho e entra aqui como condição da fila, conforme registra [taticas-desempenho.md](../taticas-desempenho.md).

O registro guarda o pedido e o resultado de cada chave enviada no cabeçalho `Idempotency-Key`. O envio repetido com a mesma chave aguarda o resultado do primeiro envio mesmo que ele ainda esteja em processamento. A mesma chave enviada com outro aluno ou outra turma é recusada com a exceção `ChaveReutilizada`, que a rota traduz no código HTTP 422.

[`RegistroIdempotencia.executar`, em `matricula/idempotencia.py`](../../src/servico_matricula/matricula/idempotencia.py#L34-L41)

```python
        registrado = self._resultados.get(chave)
        if registrado is not None:
            pedido_original, resultado = registrado
            if pedido_original != pedido:
                raise ChaveReutilizada("Chave de idempotência já usada em outro pedido")
            # Envio repetido: aguarda o mesmo resultado do primeiro envio,
            # mesmo que ele ainda esteja em processamento.
            return await asyncio.shield(resultado)
```

O registro distingue dois tipos de falha. A recusa de negócio por turma lotada ou por aluno inelegível fica registrada como resultado definitivo, porque repetir o pedido não mudaria a resposta. A falha transitória por fila cheia libera a chave para que o reenvio do aluno seja processado de novo.

[`RegistroIdempotencia.executar`, em `matricula/idempotencia.py`](../../src/servico_matricula/matricula/idempotencia.py#L43-L58)

```python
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
```

O custo declarado da idempotência é a memória. O registro guarda o resultado de cada chave durante a vida do processo e cresce sem limite, o que ficou registrado como pendência na revisão de ponta a ponta.

```bash
pytest tests/test_idempotencia.py tests/test_api.py -v
```

O comportamento também pode ser observado no serviço em execução. Com o servidor iniciado por `uvicorn servico_matricula.principal:app --port 8000`, o mesmo comando enviado duas vezes com a mesma chave recebe duas respostas 201 com o mesmo número de comprovante e o mesmo horário de confirmação.

```bash
curl -X POST http://localhost:8000/matriculas \
  -H 'Content-Type: application/json' -H 'Idempotency-Key: abc' \
  -d '{"matricula_aluno": "000002", "codigo_turma": "ES1-T01"}'
```

### Manter cópias dos dados

Toda confirmação lê a descrição da turma, por isso a mesma leitura se repete milhares de vezes nos primeiros minutos do pico. A descrição não muda durante a janela de matrícula. A tática de manter cópias dos dados guarda a descrição em memória durante um tempo de validade de 60 segundos.

O cache envolve o catálogo e respeita o mesmo contrato `ConsultaOferta`, de modo que o módulo de matrícula não percebe a troca. A leitura da turma só vai à origem quando a cópia guardada não existe ou passou da validade.

[`CacheOferta.obter_turma`, em `oferta/cache.py`](../../src/servico_matricula/oferta/cache.py#L38-L43)

```python
    async def obter_turma(self, codigo: str) -> TurmaOfertada | None:
        guardado = self._turmas.get(codigo)
        if guardado is None or not self._valido(guardado[0]):
            guardado = (self._relogio(), await self._origem.obter_turma(codigo))
            self._turmas[codigo] = guardado
        return guardado[1]
```

O número de vagas muda a cada confirmação e por isso nunca passa pelo cache. A consulta e a reserva de vagas vão sempre direto à origem. O limite da tática é que uma alteração na descrição de uma turma leva até 60 segundos para aparecer, enquanto o número de vagas continua exato.

[`CacheOferta`, em `oferta/cache.py`](../../src/servico_matricula/oferta/cache.py#L45-L49)

```python
    async def vagas_disponiveis(self, codigo: str) -> int:
        return await self._origem.vagas_disponiveis(codigo)

    async def reservar_vaga(self, codigo: str) -> bool:
        return await self._origem.reservar_vaga(codigo)
```

```bash
pytest tests/test_cache_oferta.py -v
```

### Táticas ligadas na raiz de composição

Os módulos de domínio não conhecem as táticas. A raiz de composição envolve o catálogo com o cache antes de entregá-lo à matrícula e envolve o serviço de matrícula com a fila. Os parâmetros da fila vêm das variáveis de ambiente `ACME_TRABALHADORES_FILA` e `ACME_CAPACIDADE_FILA`, com os padrões de 32 trabalhadores e 2.000 posições.

[`criar_aplicacao`, em `principal.py`](../../src/servico_matricula/principal.py#L41-L50)

```python
    if trabalhadores_fila is None:
        trabalhadores_fila = _inteiro_do_ambiente("ACME_TRABALHADORES_FILA", 32)
    if capacidade_fila is None:
        capacidade_fila = _inteiro_do_ambiente("ACME_CAPACIDADE_FILA", 2000)

    catalogo = CatalogoOferta(gerar_turmas(), latencia_leitura_s=latencia_oferta_s)
    oferta = CacheOferta(catalogo, validade_s=60.0)
    elegibilidade = ServicoElegibilidade(FachadaNucleoSimulada(latencia_s=latencia_nucleo_s))
    matricula = ServicoMatricula(oferta, elegibilidade, RepositorioMatriculas())
    fila = FilaConfirmacao(matricula, trabalhadores=trabalhadores_fila, capacidade=capacidade_fila)
```

A fila é iniciada e encerrada no ciclo de vida da aplicação. O registro de idempotência é entregue à rota de confirmação.

[`criar_aplicacao`, em `principal.py`](../../src/servico_matricula/principal.py#L52-L56)

```python
    @asynccontextmanager
    async def ciclo_de_vida(_: FastAPI):
        await fila.iniciar()
        yield
        await fila.encerrar()
```

O contrato de proibição do `lint-imports` recebeu o arquivo novo do cache. O cache entrou na lista de implementações da oferta que o módulo de matrícula não pode importar, por isso a matrícula continua dependendo só do contrato público.

[`pyproject.toml`](../../pyproject.toml#L50-L59)

```toml
name = "O módulo de matrícula usa só os contratos públicos de oferta e de elegibilidade"
type = "forbidden"
source_modules = ["servico_matricula.matricula"]
forbidden_modules = [
    "servico_matricula.oferta.catalogo",
    "servico_matricula.oferta.api",
    "servico_matricula.oferta.cache",
    "servico_matricula.elegibilidade.verificador",
    "servico_matricula.elegibilidade.fachada_nucleo",
]
```

```bash
lint-imports
```

## Artefatos ligados

A fila, a idempotência e o cache respondem ao cenário de desempenho de [cenarios-qualidade.md](../cenarios-qualidade.md). A confirmação idempotente responde também ao cenário de confirmação repetida pelo aluno, que foi derivado do cenário de desempenho. O documento [taticas-desempenho.md](../taticas-desempenho.md) registra o lugar no código de cada tática com o efeito sobre o pico e o custo assumido. A [tabela de rastreabilidade](../rastreabilidade.md) ganhou uma linha para cada uma das táticas. O [registro de decisão](../adr/0001-estilo-interno-monolito-modular.md) continua válido porque as táticas ficam dentro dos módulos e na raiz de composição. O comando `git diff --stat 04-adr 05-taticas` lista os arquivos da fila, da idempotência e do cache com os testes de cada um e o documento de táticas.

## Verificação da etapa

Os testes desta etapa verificam o comportamento das táticas. A evidência de desempenho depende do teste de carga da etapa seguinte.

| Item conferido | Resultado nesta marca |
| --- | --- |
| Cada tática tem efeito e custo registrados | Conferido nas três linhas de [taticas-desempenho.md](../taticas-desempenho.md) |
| A fila limita a concorrência sobre o núcleo | Conferido pelo teste com 40 pedidos e 4 trabalhadores |
| A fila cheia recusa o pedido na hora | Conferido pelo teste `test_fila_cheia_recusa_o_pedido_na_hora`. A resposta 503 da rota ainda não tem teste próprio nesta marca |
| O reenvio com a mesma chave não reserva outra vaga | Conferido pelo teste de envios simultâneos com a mesma chave, que executa a operação uma vez |
| O número de vagas não passa pelo cache | Conferido pelo teste `test_vagas_nunca_passam_pelo_cache` |
| O contrato de dependência recebeu o arquivo novo do cache | Conferido na lista de proibições da matrícula, sem nenhum contrato relaxado |
| `pytest` e `lint-imports` terminam sem falha | Conferido com 31 testes aprovados e três contratos mantidos |

## Referências

- Len Bass, Paul Clements e Rick Kazman. *Software Architecture in Practice*. 4ª edição. Addison-Wesley, 2021.
- Rick Kazman, Mark Klein e Paul Clements. *ATAM: Method for Architecture Evaluation*. Software Engineering Institute, 2000.
