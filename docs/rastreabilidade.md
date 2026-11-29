# Rastreabilidade entre cenários, decisões e código

A tabela liga cada cenário de qualidade de `docs/cenarios-qualidade.md` às decisões que respondem a ele, aos elementos de código que realizam essas decisões e à verificação que confirma o resultado. Uma linha com verificação pendente indica uma decisão ainda sem evidência automática. Todas as verificações automáticas da tabela, inclusive o teste de carga em modo curto, são executadas pela esteira de integração contínua definida em `.github/workflows/ci.yml` a cada alteração do código.

| Cenário | Decisão | Código | Verificação |
| --- | --- | --- | --- |
| Desempenho na abertura da matrícula | Monolito modular, com chamadas entre módulos no mesmo processo ([registro de decisão](adr/0001-estilo-interno-monolito-modular.md)) | `src/servico_matricula/principal.py`, que compõe os três módulos num único processo | Teste de carga em `carga/locustfile.py`, com a meta de 4 segundos no percentil 95, reprovado na execução com 5.800 sessões, com percentil 95 de 6.500 milissegundos e 55,55% de falhas |
| Desempenho na abertura da matrícula | Fronteiras explícitas entre oferta, elegibilidade e matrícula, para permitir a extração futura do módulo de matrícula ([registro de decisão](adr/0001-estilo-interno-monolito-modular.md)) | `contrato.py` de cada módulo em `src/servico_matricula/` | Contratos de dependência do `pyproject.toml`, verificados pelo `lint-imports`, e `tests/test_arquitetura.py` |
| Desempenho na abertura da matrícula | Fila com capacidade limitada e número fixo de trabalhadores ([táticas de desempenho](taticas-desempenho.md)) | `src/servico_matricula/matricula/fila.py` | `tests/test_fila_confirmacao.py` e teste de carga em `carga/locustfile.py` |
| Desempenho na abertura da matrícula | Cache da descrição das turmas ([táticas de desempenho](taticas-desempenho.md)) | `src/servico_matricula/oferta/cache.py` | `tests/test_cache_oferta.py` |
| Disponibilidade com o núcleo acadêmico degradado | Tempo limite de 2 segundos na chamada ao núcleo, com resposta HTTP 503 e orientação de repetir o pedido | `src/servico_matricula/elegibilidade/verificador.py` e `src/servico_matricula/matricula/api.py` | `tests/test_elegibilidade.py` e `tests/test_api.py` |
| Disponibilidade com o núcleo acadêmico degradado | Acesso ao núcleo apenas pela fachada da camada anticorrupção | `src/servico_matricula/elegibilidade/fachada_nucleo.py` | Contrato de dependência que proíbe acesso direto ao banco do núcleo |
| Disponibilidade com a falha de uma instância do serviço | Nenhuma decisão registrada. A limitação consta das consequências do [registro de decisão](adr/0001-estilo-interno-monolito-modular.md) e de `docs/revisao.md` | Estado em memória, que impede mais de uma instância | Pendente |
| Confirmação repetida pelo aluno | Recusa de segunda matrícula do mesmo aluno na mesma turma | `src/servico_matricula/matricula/servico.py` | `tests/test_matricula.py` |
| Confirmação repetida pelo aluno | Confirmação idempotente por chave ([táticas de desempenho](taticas-desempenho.md)) | `src/servico_matricula/matricula/idempotencia.py` | `tests/test_idempotencia.py` e `tests/test_api.py` |

O modelo C4 em `docs/c4/workspace.dsl` repete, na visão de componentes, as dependências entre módulos verificadas pelos contratos do `pyproject.toml`.
