# Do contêiner aos componentes em Python

> **Repositório do projeto:** https://github.com/aulas-marco/acme-servico-matricula. O estado do código ao fim desta etapa está na marca `03-modulos`. Para obtê-lo, execute `git clone https://github.com/aulas-marco/acme-servico-matricula.git`, entre na pasta `acme-servico-matricula` e execute `git checkout 03-modulos`.

## Pergunta de arquitetura

Como dividir o serviço de matrícula em componentes com fronteiras que continuem respeitadas depois de cada alteração do código?

## Contexto em diagrama

O serviço de matrícula é um dos contêineres da solução ACME e fica entre o *gateway* de APIs e a camada anticorrupção diante do núcleo COBOL.

![Visão de contêineres da solução ACME com o serviço de matrícula em destaque](figuras/solucao-conteineres.svg)

Esta etapa desce do nível de contêiner ao nível de componentes. O serviço continua sendo um único processo com três módulos, um para cada responsabilidade descrita no enunciado. O módulo de oferta publica as turmas, o módulo de elegibilidade verifica se o aluno pode se inscrever e o módulo de matrícula confirma a inscrição.

![Recorte da etapa com o serviço de matrícula aberto nos módulos de oferta, elegibilidade e matrícula](figuras/03-modulos-recorte.svg)

A visão de componentes mostra as regras de dependência entre os módulos. A raiz de composição cria os módulos e liga os contratos que cada módulo publica. O módulo de matrícula depende só dos contratos públicos de oferta e de elegibilidade, que não dependem um do outro. A elegibilidade é o único módulo que chama a camada anticorrupção diante do núcleo COBOL.

![Visão de componentes do serviço de matrícula com as dependências permitidas e as proibidas](figuras/componentes-servico.svg)

## Conceitos e onde estão no código

No modelo C4 de Simon Brown, componente é um agrupamento de código com responsabilidade definida que fica atrás de uma interface dentro de um contêiner. Richards e Ford descrevem o monolito modular como o estilo em que o sistema é uma única unidade implantável dividida em módulos com fronteiras explícitas. A decisão formal por esse estilo está no registro de decisão arquitetural da etapa `04-adr`.

### Ocultação de informação e contrato público de cada módulo

O critério de decomposição proposto por David Parnas é a ocultação de informação. Cada módulo esconde uma decisão de projeto que pode mudar e expõe uma interface estável. No serviço de matrícula, a interface de cada módulo é o arquivo `contrato.py`, que é o único arquivo do módulo que outro módulo pode importar. O contrato da oferta publica a turma como dado imutável e as operações como um protocolo do Python, sem informar onde as turmas ficam guardadas.

[`TurmaOfertada`, em `oferta/contrato.py`](../../src/servico_matricula/oferta/contrato.py#L11-L19)

```python
@dataclass(frozen=True)
class TurmaOfertada:
    """Turma aberta para inscrição no período de matrícula."""

    codigo: str
    codigo_disciplina: str
    nome_disciplina: str
    vagas_totais: int
    pre_requisitos: tuple[str, ...] = ()
```

[`ConsultaOferta`, em `oferta/contrato.py`](../../src/servico_matricula/oferta/contrato.py#L22-L33)

```python
class ConsultaOferta(Protocol):
    """Operações que o módulo de oferta oferece aos demais módulos."""

    async def listar_turmas(self) -> list[TurmaOfertada]: ...

    async def obter_turma(self, codigo: str) -> TurmaOfertada | None: ...

    async def vagas_disponiveis(self, codigo: str) -> int: ...

    async def reservar_vaga(self, codigo: str) -> bool:
        """Reserva uma vaga e devolve False quando a turma está lotada."""
        ...
```

A implementação da oferta é a classe [`CatalogoOferta`, em `oferta/catalogo.py`](../../src/servico_matricula/oferta/catalogo.py#L40-L70), que fica atrás desse protocolo. A troca da memória por um banco de dados alteraria só essa classe. O contrato da elegibilidade tem a mesma forma, com o resultado da verificação e o protocolo do verificador.

[`VerificadorElegibilidade`, em `elegibilidade/contrato.py`](../../src/servico_matricula/elegibilidade/contrato.py#L17-L25)

```python
class VerificadorElegibilidade(Protocol):
    async def verificar(
        self, matricula_aluno: str, pre_requisitos: tuple[str, ...]
    ) -> ResultadoElegibilidade:
        """Verifica a situação do aluno e os pré-requisitos da disciplina."""
        ...
```

```bash
pytest tests/test_oferta.py -v
```

### Independência entre oferta e elegibilidade

A elegibilidade precisa dos pré-requisitos da turma, que a forma mais curta obteria importando o contrato da oferta. O verificador recebe os pré-requisitos como textos e nunca recebe a turma, de modo que os dois módulos permanecem independentes e podem mudar em ritmos diferentes.

[`ServicoElegibilidade.verificar`, em `elegibilidade/verificador.py`](../../src/servico_matricula/elegibilidade/verificador.py#L19-L39)

```python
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
```

### Camada anticorrupção no código

A elegibilidade é o único módulo que consulta o núcleo acadêmico, sempre pela fachada da camada anticorrupção. O protocolo da fachada devolve a situação do aluno já traduzida para o modelo do serviço de matrícula, por isso o código novo nunca recebe o formato de dados do núcleo.

[`SituacaoAcademica`, em `elegibilidade/fachada_nucleo.py`](../../src/servico_matricula/elegibilidade/fachada_nucleo.py#L18-L25)

```python
@dataclass(frozen=True)
class SituacaoAcademica:
    """Situação do aluno já traduzida para o modelo do serviço de matrícula."""

    matricula_aluno: str
    ativo: bool
    pendencia_financeira: bool
    disciplinas_cursadas: frozenset[str]
```

[`FachadaNucleoAcademico`, em `elegibilidade/fachada_nucleo.py`](../../src/servico_matricula/elegibilidade/fachada_nucleo.py#L28-L29)

```python
class FachadaNucleoAcademico(Protocol):
    async def consultar_situacao(self, matricula_aluno: str) -> SituacaoAcademica | None: ...
```

O repositório não se conecta ao núcleo acadêmico. A classe simulada respeita o mesmo protocolo e gera de forma determinística os 38.400 alunos ativos do enunciado, com uma latência configurável que representa o tempo da chamada ao núcleo e que a raiz de composição define em 50 milissegundos.

[`FachadaNucleoSimulada`, em `elegibilidade/fachada_nucleo.py`](../../src/servico_matricula/elegibilidade/fachada_nucleo.py#L49-L64)

```python
class FachadaNucleoSimulada:
    """Substituto da fachada real, com os alunos de 000001 a 038400."""

    def __init__(self, latencia_s: float = 0.0, total_alunos: int = TOTAL_ALUNOS_ATIVOS):
        self._latencia_s = latencia_s
        self._total_alunos = total_alunos

    async def consultar_situacao(self, matricula_aluno: str) -> SituacaoAcademica | None:
        if self._latencia_s:
            await asyncio.sleep(self._latencia_s)
        if not matricula_aluno.isdigit():
            return None
        numero = int(matricula_aluno)
        if not 1 <= numero <= self._total_alunos:
            return None
        return gerar_situacao(numero)
```

```bash
pytest tests/test_elegibilidade.py -v
```

### Matrícula dependente só de contratos

O serviço de matrícula recebe a oferta e a elegibilidade pelos tipos dos contratos públicos `ConsultaOferta` e `VerificadorElegibilidade`. O serviço não conhece a implementação que está por trás de cada contrato. O método `confirmar` repete a verificação de duplicidade depois da espera pela elegibilidade, porque outro pedido do mesmo aluno pode ter sido confirmado durante essa espera.

[`ServicoMatricula`, em `matricula/servico.py`](../../src/servico_matricula/matricula/servico.py#L16-L46)

```python
class ServicoMatricula:
    def __init__(
        self,
        oferta: ConsultaOferta,
        elegibilidade: VerificadorElegibilidade,
        repositorio: RepositorioMatriculas,
    ):
        self._oferta = oferta
        self._elegibilidade = elegibilidade
        self._repositorio = repositorio

    async def confirmar(self, pedido: PedidoMatricula) -> ComprovanteMatricula:
        turma = await self._oferta.obter_turma(pedido.codigo_turma)
        if turma is None:
            raise TurmaInexistente(f"Turma {pedido.codigo_turma} não encontrada")
        if self._repositorio.existe(pedido):
            raise MatriculaDuplicada("Aluno já matriculado nesta turma")

        resultado = await self._elegibilidade.verificar(
            pedido.matricula_aluno, turma.pre_requisitos
        )
        if not resultado.elegivel:
            raise AlunoInelegivel(resultado.motivo or "Aluno inelegível")

        # A verificação de duplicidade é repetida porque, durante a espera pela
        # elegibilidade, outro pedido do mesmo aluno pode ter sido confirmado.
        if self._repositorio.existe(pedido):
            raise MatriculaDuplicada("Aluno já matriculado nesta turma")
        if not await self._oferta.reservar_vaga(pedido.codigo_turma):
            raise TurmaSemVagas(f"Turma {pedido.codigo_turma} sem vagas")
        return self._repositorio.registrar(pedido)
```

As recusas do serviço são exceções declaradas no contrato da matrícula. A rota HTTP traduz cada recusa num código de resposta, conforme a tabela abaixo.

[`api.py`](../../src/servico_matricula/matricula/api.py#L18-L23)

```python
CODIGO_HTTP_POR_RECUSA: dict[type[MatriculaRecusada], int] = {
    TurmaInexistente: 404,
    AlunoInelegivel: 422,
    TurmaSemVagas: 409,
    MatriculaDuplicada: 409,
}
```

```bash
pytest tests/test_matricula.py tests/test_api.py -v
```

### Raiz de composição

Mark Seemann define a raiz de composição como o ponto único da aplicação em que as implementações concretas são criadas e ligadas pelas interfaces. Os módulos recebem as dependências prontas e não sabem qual implementação foi escolhida. No serviço de matrícula esse ponto é a função `criar_aplicacao` do arquivo `principal.py`, que é o único arquivo a importar as implementações concretas dos três módulos.

[`criar_aplicacao`, em `principal.py`](../../src/servico_matricula/principal.py#L49-L54)

```python
    oferta = CatalogoOferta(gerar_turmas(), latencia_leitura_s=latencia_oferta_s)
    elegibilidade = ServicoElegibilidade(FachadaNucleoSimulada(latencia_s=latencia_nucleo_s))
    matricula = ServicoMatricula(oferta, elegibilidade, RepositorioMatriculas())
```

### Contratos de dependência como função de adequação das fronteiras

Contrato de dependência é a regra sobre quais módulos podem importar quais, escrita num formato que uma ferramenta verifica. Ford, Parsons e Kua classificam esse tipo de verificação como função de adequação. O contrato de camadas controla a direção das dependências. A composição fica acima da matrícula, que fica acima de oferta e elegibilidade. A barra vertical entre os dois últimos declara que esses módulos não podem importar um ao outro.

[`pyproject.toml`](../../pyproject.toml#L41-L47)

```toml
name = "Camadas do monolito modular: composição acima de matrícula, que fica acima de oferta e elegibilidade, independentes entre si"
type = "layers"
layers = [
    "servico_matricula.principal",
    "servico_matricula.matricula",
    "servico_matricula.oferta | servico_matricula.elegibilidade",
]
```

O contrato de proibição controla quais arquivos de um módulo outro módulo pode importar. A matrícula pode importar só os arquivos de contrato, porque todo o restante de oferta e de elegibilidade consta da lista de módulos proibidos.

[`pyproject.toml`](../../pyproject.toml#L50-L59)

```toml
name = "O módulo de matrícula usa só os contratos públicos de oferta e de elegibilidade"
type = "forbidden"
source_modules = ["servico_matricula.matricula"]
forbidden_modules = [
    "servico_matricula.oferta.catalogo",
    "servico_matricula.oferta.api",
    "servico_matricula.elegibilidade.verificador",
    "servico_matricula.elegibilidade.fachada_nucleo",
]
```

```bash
lint-imports
```

A demonstração da falha confirma que os contratos detectam uma importação proibida. Para isso, acrescente em `matricula/servico.py` a importação de `servico_matricula.oferta.catalogo` e em `elegibilidade/verificador.py` a importação de `servico_matricula.oferta.contrato`. O `lint-imports` termina com código de saída 1 e aponta dois contratos violados com o arquivo e a linha de cada importação. O comando `git restore src` desfaz as duas edições, depois do qual o `lint-imports` volta a marcar os três contratos como `KEPT`.

## Artefatos ligados

O desenho dos módulos responde aos [cenários de qualidade](../cenarios-qualidade.md) de desempenho e de disponibilidade. O [README](../../README.md) passou a listar a raiz de composição e os três módulos. Em relação à marca anterior, esta etapa acrescenta o código dos três módulos com os testes de cada um e dois contratos de dependência. O registro de decisão pelo monolito modular e o modelo C4 como código entram nas etapas seguintes.

## Verificação da etapa

A conferência usa os contratos de dependência para confirmar que nenhuma importação passa de um módulo para a implementação de outro. A demonstração com as duas importações proibidas confirma que a verificação reprova quando deve.

| Item conferido | Resultado nesta marca |
| --- | --- |
| A matrícula importa só os contratos de oferta e de elegibilidade | Conferido nas importações de `matricula/servico.py` e pelo contrato de proibição |
| A elegibilidade não depende da oferta | Conferido pelo verificador, que recebe os pré-requisitos como textos, e pelo contrato de camadas |
| Só a raiz de composição conhece as implementações concretas | Conferido em `principal.py` |
| Dois pedidos simultâneos do mesmo aluno não duplicam a matrícula | Conferido pela segunda verificação de duplicidade em `confirmar` |
| Os contratos detectam uma importação proibida | Conferido pela demonstração com dois contratos violados |
| `pytest` e `lint-imports` terminam sem falha | Conferido com 18 testes aprovados e três contratos mantidos |

## Referências

- Simon Brown. *The C4 model for visualising software architecture*. Disponível em c4model.com.
- Mark Richards e Neal Ford. *Fundamentals of Software Architecture*. O'Reilly, 2020.
- David Parnas. On the Criteria To Be Used in Decomposing Systems into Modules. *Communications of the ACM*, 1972.
- Mark Seemann. *Dependency Injection in .NET*. Manning, 2011.
- Neal Ford, Rebecca Parsons e Patrick Kua. *Building Evolutionary Architectures*. O'Reilly, 2017.
