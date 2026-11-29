# Rastreabilidade entre cenários, decisões e código

A tabela liga cada cenário de qualidade de `docs/cenarios-qualidade.md` às decisões que respondem a ele, aos elementos de código que realizam essas decisões e à verificação que confirma o resultado. Uma linha com verificação pendente indica uma decisão ainda sem evidência automática. Todas as verificações automáticas da tabela, inclusive o teste de carga em modo curto, são executadas pela esteira de integração contínua definida em `.github/workflows/ci.yml` a cada alteração do código.

| Cenário | Decisão | Código | Verificação |
| --- | --- | --- | --- |
| Desempenho na abertura da matrícula | Monolito modular, com chamadas entre módulos no mesmo processo ([registro de decisão](adr/0001-estilo-interno-monolito-modular.md)) | `src/servico_matricula/principal.py`, que compõe os três módulos num único processo | Teste de carga em `carga/locustfile.py`, com a meta de 4 segundos no percentil 95 |
| Desempenho na abertura da matrícula | Fronteiras explícitas entre oferta, elegibilidade e matrícula, para permitir a extração futura do módulo de matrícula ([registro de decisão](adr/0001-estilo-interno-monolito-modular.md)) | `contrato.py` de cada módulo em `src/servico_matricula/` | Contratos de dependência do `pyproject.toml`, verificados pelo `lint-imports`, e `tests/test_arquitetura.py` |
| Desempenho na abertura da matrícula | Fila com capacidade limitada e número fixo de trabalhadores ([táticas de desempenho](taticas-desempenho.md)) | `src/servico_matricula/matricula/fila.py` | `tests/test_fila_confirmacao.py` e teste de carga em `carga/locustfile.py` |
| Desempenho na abertura da matrícula | Cache da descrição das turmas ([táticas de desempenho](taticas-desempenho.md)) | `src/servico_matricula/oferta/cache.py` | `tests/test_cache_oferta.py` |
| Disponibilidade com o núcleo acadêmico degradado | Acesso ao núcleo apenas pela fachada da camada anticorrupção | `src/servico_matricula/elegibilidade/fachada_nucleo.py` | Contrato de dependência que proíbe acesso direto ao banco do núcleo |
| Disponibilidade com a falha de uma instância do serviço | Nenhuma decisão registrada | Estado em memória, que impede mais de uma instância | Pendente |
| Confirmação repetida pelo aluno | Recusa de segunda matrícula do mesmo aluno na mesma turma | `src/servico_matricula/matricula/servico.py` | `tests/test_matricula.py` |
| Confirmação repetida pelo aluno | Confirmação idempotente por chave ([táticas de desempenho](taticas-desempenho.md)) | `src/servico_matricula/matricula/idempotencia.py` | `tests/test_idempotencia.py` e `tests/test_api.py` |
