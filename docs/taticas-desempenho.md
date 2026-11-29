# Táticas de desempenho do serviço de matrícula

Tática é uma decisão de projeto que influencia a resposta de um sistema a um estímulo de qualidade. A definição é de Bass, Clements e Kazman no capítulo 9 da 4ª edição de *Software Architecture in Practice*. As táticas abaixo respondem ao cenário de desempenho na abertura da matrícula, com 5.800 sessões simultâneas e confirmação em até 4 segundos para 95% das requisições.

| Tática | Onde está no código | O que muda na resposta ao pico | Custo assumido |
| --- | --- | --- | --- |
| Fila com capacidade limitada e número fixo de trabalhadores, que corresponde às táticas de limitar o tamanho das filas e de escalonar recursos | `src/servico_matricula/matricula/fila.py` | O núcleo acadêmico recebe no máximo o número de chamadas simultâneas definido pelos trabalhadores, e o excesso é recusado na hora com o código HTTP 503 | Parte dos alunos recebe a orientação de repetir o pedido, e o tempo de espera na fila entra nos 4 segundos |
| Confirmação idempotente pela chave enviada no cabeçalho `Idempotency-Key` | `src/servico_matricula/matricula/idempotencia.py` | O reenvio do mesmo pedido não ocupa a fila nem reserva outra vaga, e o aluno pode repetir o pedido recusado por fila cheia sem risco de matrícula duplicada | O serviço guarda o resultado de cada chave, o que consome memória durante a janela |
| Cache da descrição das turmas, que corresponde à tática de manter cópias dos dados | `src/servico_matricula/oferta/cache.py` | A leitura da turma, feita em toda confirmação, deixa de ir ao catálogo durante a validade de 60 segundos | Uma alteração na descrição de uma turma leva até 60 segundos para aparecer. O número de vagas não passa pelo cache e continua exato |

A fila responde também a uma causa registrada no caso ACME. O incidente de maior duração na abertura da matrícula aconteceu quando o monitor CICS do núcleo atingiu o limite de tarefas concorrentes. O número fixo de trabalhadores impede que o serviço de matrícula envie ao núcleo mais chamadas simultâneas do que a capacidade combinada.

A idempotência não consta do catálogo de táticas de desempenho de Bass, Clements e Kazman. Ela entra aqui como condição para a tática da fila, porque a recusa por fila cheia só é aceitável quando o aluno pode repetir o pedido com segurança.

## Parâmetros

| Variável de ambiente | Padrão | Efeito |
| --- | --- | --- |
| `ACME_TRABALHADORES_FILA` | 32 | Número máximo de confirmações processadas ao mesmo tempo |
| `ACME_CAPACIDADE_FILA` | 2000 | Pedidos que podem aguardar na fila antes da recusa com o código HTTP 503 |
| `ACME_TEMPO_LIMITE_NUCLEO_MS` | 2000 | Tempo máximo de espera pela resposta do núcleo antes da recusa com o código HTTP 503, tática de disponibilidade acrescentada na revisão de ponta a ponta |
| `ACME_LATENCIA_NUCLEO_MS` | 50 | Latência simulada da chamada ao núcleo acadêmico pela camada anticorrupção |
| `ACME_LATENCIA_OFERTA_MS` | 20 | Latência simulada da leitura do catálogo de turmas |

Os valores padrão são suposições para a execução local. Os valores de produção dependem da capacidade combinada com a equipe do núcleo e são confirmados pelo teste de carga.
