# O serviço de matrícula como parte da solução ACME

> **Repositório do projeto:** https://github.com/aulas-marco/acme-servico-matricula. O estado do código ao fim desta etapa está na marca `01-contexto`. Para obtê-lo, execute `git clone https://github.com/aulas-marco/acme-servico-matricula.git`, entre na pasta `acme-servico-matricula` e execute `git checkout 01-contexto`.

## Pergunta de arquitetura

Qual parte da solução ACME este repositório constrói, quais requisitos orientam essa parte e que restrição o código precisa respeitar desde o primeiro arquivo?

## Contexto em diagrama

A solução de modernização da ACME mantém o núcleo acadêmico em COBOL sem alteração de código. Os serviços novos ficam à frente do núcleo e recebem as requisições do portal e do aplicativo do aluno por um *gateway* de APIs. O serviço de matrícula é um desses serviços e é o único contêiner que este repositório constrói.

![Visão de contêineres da solução ACME com o serviço de matrícula em destaque](figuras/solucao-conteineres.svg)

O recorte desta etapa mostra a situação de cada contêiner no repositório. A camada anticorrupção é substituída por um adaptador simulado com o mesmo contrato da fachada, que devolve dados do núcleo gerados em memória. Um contrato de dependência verificado a cada execução proíbe o acesso direto do serviço ao banco Oracle do núcleo acadêmico.

![Recorte do projeto com o serviço construído, o adaptador simulado no lugar da camada anticorrupção e o acesso direto ao banco marcado como proibido](figuras/01-contexto-recorte.svg)

## Conceitos e onde estão no código

Cada conceito desta etapa tem a definição, o trecho do repositório que o realiza e o comando que confere o resultado. Nesta marca o código ainda é mínimo, por isso a maior parte dos trechos vem do enunciado e da configuração do projeto.

### Contêiner e recorte do projeto

No modelo C4 de Simon Brown, contêiner é a unidade executável ou de armazenamento de dados que precisa estar em execução para o sistema funcionar. Uma aplicação web, um serviço e um banco de dados são exemplos de contêiner. Abaixo do contêiner ficam os níveis de componentes e de código, que são os níveis tratados neste projeto. O enunciado registra a situação de cada contêiner da solução no recorte do repositório.

[`enunciado.md`](../../docs/enunciado.md#L7-L17)

```markdown
## Recorte do contêiner

No modelo C4 de Simon Brown, contêiner é uma unidade executável ou de armazenamento de dados que precisa estar em execução para o sistema funcionar. Aplicações web, serviços e bancos de dados são exemplos de contêiner. Este projeto trata de um único contêiner da solução ACME, o serviço de matrícula. A partir dele, o projeto desce para os níveis de componentes e de código.

| Elemento | Situação neste projeto |
| --- | --- |
| Serviço de matrícula | Construído neste repositório |
| Portal e aplicativo do aluno | Representados pelas requisições HTTP dos testes e do teste de carga |
| *Gateway* de APIs | Fora do recorte. O serviço é chamado diretamente nos testes |
| Camada anticorrupção diante do núcleo COBOL | Existe na solução ACME. Aqui ela é substituída por um adaptador simulado com o mesmo contrato da fachada |
| Núcleo acadêmico em COBOL | Fora do recorte. Seus dados de aluno e de turma são simulados em memória |
```

Nesta marca o serviço de matrícula expõe uma única rota, que informa se o processo está no ar. A versão devolvida pela rota vem do pacote `servico_matricula`.

[`saude`, em `principal.py`](../../src/servico_matricula/principal.py#L62-L65)

```python
@app.get("/saude")
def saude() -> dict[str, str]:
    """Informa que o processo está no ar e responde a requisições."""
    return {"situacao": "ok", "versao": __version__}
```

O Uvicorn inicia o servidor local na porta 8000. A rota de saúde responde com a situação e a versão do serviço.

```bash
uvicorn servico_matricula.principal:app --port 8000
curl http://localhost:8000/saude
```

### Requisitos arquiteturalmente significativos

Bass, Clements e Kazman chamam de requisito arquiteturalmente significativo o requisito que tem efeito profundo sobre a estrutura do sistema. Sem esse requisito, a arquitetura seria diferente. No serviço de matrícula esses requisitos são o pico de 5.800 sessões simultâneas com confirmação em até 4 segundos para 95% das requisições e a disponibilidade de 99,9% durante a janela de matrícula.

[`enunciado.md`](../../docs/enunciado.md#L21-L25)

```markdown
## Requisitos de qualidade

O requisito de desempenho trata da abertura do período de matrícula. Às 08h00 do primeiro dia, o serviço precisa atender 5.800 sessões simultâneas e confirmar cada matrícula em até 4 segundos para 95% das requisições. A ordem de chegada define a prioridade de vaga em turma com lotação esgotada. Por isso o percentil 95 do tempo de confirmação decide se a inscrição do aluno é aceita antes que a vaga acabe. A medição atual do sistema legado nessa situação é de 11,8 segundos no percentil 95. A taxa de erro medida na mesma situação é de 6,3%.

O requisito de disponibilidade exige que o serviço fique disponível em 99,9% do tempo durante a janela de matrícula. O incidente mais grave registrado pela ACME na abertura da matrícula durou 260 minutos e teve como causa o esgotamento das tarefas concorrentes do monitor CICS do núcleo.
```

### Restrição e camada anticorrupção

Para Bass, Clements e Kazman, restrição é uma decisão de projeto já tomada que o arquiteto recebe pronta e não pode alterar. A cláusula de exclusividade do contrato de manutenção impede a alteração do núcleo COBOL e obriga todo acesso a passar pela camada anticorrupção. Eric Evans descreve a camada anticorrupção como a camada que oferece ao modelo novo operações simples por uma fachada e traduz os conceitos do modelo novo para os conceitos do sistema legado.

[`enunciado.md`](../../docs/enunciado.md#L27-L29)

```markdown
## Restrições

O código do núcleo COBOL não pode ser alterado até o fim da cláusula de exclusividade do contrato de manutenção. Todo acesso do serviço ao núcleo passa pela camada anticorrupção. O serviço não abre conexão com o banco Oracle do núcleo em nenhum caso.
```

### Função de adequação

Ford, Parsons e Kua definem função de adequação como uma verificação objetiva e automática de uma característica da arquitetura. A primeira função de adequação do projeto transforma a restrição em regra verificável. O contrato de dependência abaixo proíbe que qualquer arquivo do pacote `servico_matricula` importe os controladores do banco Oracle.

[`pyproject.toml`](../../pyproject.toml#L29-L37)

```toml
[tool.importlinter]
root_package = "servico_matricula"
include_external_packages = true

[[tool.importlinter.contracts]]
name = "O serviço não acessa o banco do núcleo acadêmico diretamente, só pela camada anticorrupção"
type = "forbidden"
source_modules = ["servico_matricula"]
forbidden_modules = ["oracledb", "cx_Oracle"]
```

O `lint-imports` lê o contrato e marca o resultado como `KEPT` quando nenhum arquivo do serviço importa `oracledb` ou `cx_Oracle`.

```bash
lint-imports
```

### Teste desde o primeiro arquivo de código

O projeto adota a convenção de que toda mudança de comportamento vem acompanhada de teste desde a primeira rota. O teste chama a rota de saúde pelo cliente de teste do FastAPI sem precisar de um servidor em execução.

[`test_saude_responde_ok`, em `tests/test_saude.py`](../../tests/test_saude.py#L6-L12)

```python
def test_saude_responde_ok():
    cliente = TestClient(app)

    resposta = cliente.get("/saude")

    assert resposta.status_code == 200
    assert resposta.json()["situacao"] == "ok"
```

```bash
pytest -v
```

O ambiente de execução é preparado pelos comandos da seção "Preparação do ambiente" do [README](../../README.md). O comando `git checkout 01-contexto` recupera o estado do repositório ao fim desta etapa.

## Artefatos ligados

Esta etapa parte do repositório vazio e cria o [enunciado](../enunciado.md), o [README](../../README.md), a estrutura mínima do serviço e o primeiro contrato de dependência em [pyproject.toml](../../pyproject.toml). Os cenários de qualidade, o registro de decisão arquitetural e o modelo C4 como código entram nas etapas seguintes a partir dos requisitos e da restrição descritos no enunciado.

## Verificação da etapa

| Item conferido | Resultado nesta marca |
| --- | --- |
| A restrição sobre o núcleo COBOL tem verificação automática | Conferido pelo contrato que proíbe importar os controladores do banco Oracle |
| A plataforma está registrada por técnica | Conferido na seção "Plataforma" do [README](../../README.md), que relaciona cada técnica ao produto que a realiza |
| `pytest` e `lint-imports` terminam sem falha | Conferido com um teste aprovado e um contrato mantido |

## Referências

- Simon Brown. *The C4 model for visualising software architecture*. Disponível em c4model.com.
- Len Bass, Paul Clements e Rick Kazman. *Software Architecture in Practice*. 4ª edição. Addison-Wesley, 2021.
- Eric Evans. *Domain-Driven Design*. Addison-Wesley, 2003.
- Neal Ford, Rebecca Parsons e Patrick Kua. *Building Evolutionary Architectures*. O'Reilly, 2017.
