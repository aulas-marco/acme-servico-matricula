# Revisão de ponta a ponta do serviço de matrícula

Este documento reúne o método de conferência aplicado a cada artefato antes do registro no Git, as correções feitas ao longo da construção com a forma como cada defeito foi encontrado e os achados da revisão de ponta a ponta, feita sobre o estado final do projeto.

## Método de conferência

Cada artefato passou por quatro verificações antes do registro:

1. Comparação de todo número de requisito com `docs/enunciado.md`.
2. Execução de `pytest` e de `lint-imports`, com exigência de nenhuma falha nos dois.
3. Execução da ferramenta que dá evidência objetiva do artefato, como o teste de carga para o cenário de desempenho e o validador do Structurizr para o modelo C4.
4. Releitura do texto em busca de afirmação sem fonte, que passa a ser marcada como suposição ou é retirada.

## Correções registradas durante a construção

| Artefato | Defeito encontrado | Como foi encontrado | Correção |
| --- | --- | --- | --- |
| `docs/cenarios-qualidade.md` | A resposta do cenário de núcleo degradado dizia que a confirmação "falha em tempo limitado", sem número | Conferência da medida de cada cenário | A resposta passou a usar o limite de 4 segundos do cenário de desempenho |
| `docs/cenarios-qualidade.md` | O intervalo de 30 minutos do ambiente de pico não constava do enunciado | Comparação dos números com `docs/enunciado.md` | O enunciado foi completado com o intervalo, que vem do caso ACME |
| `docs/adr/0001-estilo-interno-monolito-modular.md` | O contexto afirmava que a equipe do serviço é pequena, sem fonte | Releitura em busca de afirmação sem fonte | A afirmação virou suposição explícita de uma única equipe responsável pelos três módulos |
| `carga/locustfile.py` | A primeira execução aprovou a meta de 4 segundos com 100% de falhas. Outro processo ocupava a porta 8000, todas as requisições receberam o código HTTP 404, e as respostas de erro rápidas deram percentil 95 de 6 milissegundos | Leitura do relatório completo da execução, que mostrava as falhas ao lado da aprovação | A função de adequação passou a reprovar também taxa de falhas acima de 0,1%, e o script passou a recusar a execução quando a porta já está em uso ou quando o serviço não responde |
| `carga/locustfile.py` | Na execução com mais de um processo, a verificação da meta rodava também no processo trabalhador, que não tem estatísticas, e imprimia uma reprovação falsa | Mesma execução, que mostrou duas mensagens de resultado contraditórias | A verificação passou a rodar só no processo coordenador |
| `README.md` | O comando para executar a esteira localmente falhava no envio do artefato do teste de carga | Execução local da esteira com o `act` | O comando passou a criar um servidor local de artefatos |

## Achados da revisão de ponta a ponta

| Achado | Situação |
| --- | --- |
| O cenário de disponibilidade com o núcleo degradado não tinha nenhuma tática no código. Um núcleo lento prendia o pedido e o trabalhador da fila até a resposta | Corrigido. A chamada ao núcleo tem tempo limite de 2 segundos, e o pedido recebe o código HTTP 503 com a orientação de repetir. A consulta de turmas continua respondendo. Testes em `tests/test_elegibilidade.py` e `tests/test_api.py` |
| As recusas por regra de negócio, como turma lotada e aluno inelegível, entram no percentil 95 da confirmação com tempo menor que o de uma confirmação completa. Numa execução local com 1.000 sessões durante 40 segundos, elas foram 13,6% das confirmações | Parcialmente tratado. O teste de carga passou a contar as recusas à parte e a exibir a proporção. O cálculo do percentil apenas sobre as confirmações aceitas fica pendente |
| O teste de carga em modo curto, com 50 sessões, e a execução local com 1.000 sessões atingiram a meta. A execução completa, com 5.800 sessões por 10 minutos, reprovou a função de adequação, com percentil 95 da confirmação de 6.500 milissegundos e 55,55% das confirmações recusadas com o código HTTP 503, e as recusas por regra de negócio foram 42,7% das confirmações. O relatório está em `carga/resultados/exemplo-completo-terminal.txt` | Pendente. O cenário de desempenho não é atendido nesta versão. A execução usou uma única máquina, com o gerador de carga e o serviço no mesmo processador, e o relatório não separa a recusa por fila cheia da recusa por tempo limite do núcleo |
| O estado das matrículas e o registro de idempotência ficam na memória do processo. O serviço não pode rodar com mais de uma instância, e o cenário de falha de uma instância não é atendido | Limitação conhecida, registrada nas consequências do registro de decisão |
| O registro de idempotência cresce sem limite durante a vida do processo | Pendente. A solução esperada é um tempo de validade por chave, maior que a janela de reenvio do portal |
| A base do percentual de 99,9% não está definida. O caso ACME converte o percentual em 43 minutos por mês, e o enunciado fala em tempo da janela de matrícula | Pendente, listado nos pontos em aberto de `docs/cenarios-qualidade.md` |
| As referências de capítulo dos livros citados não foram conferidas na edição impressa | Pendente de conferência |

## Modelo C4

O modelo C4 do serviço está escrito como código em `docs/c4/workspace.dsl` e tem três visões. A visão de contexto mostra o aluno e o sistema acadêmico da ACME. A visão de contêineres mostra o serviço de matrícula entre o *gateway* de APIs e a camada anticorrupção diante do núcleo COBOL. A visão de componentes mostra a raiz de composição e os módulos de oferta, de elegibilidade e de matrícula, com as mesmas dependências verificadas pelos contratos do `pyproject.toml`. O modelo foi validado pelo validador do Structurizr A esteira de integração contínua repete essa validação a cada alteração do modelo.
