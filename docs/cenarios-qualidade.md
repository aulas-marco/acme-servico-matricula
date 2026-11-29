# Cenários de qualidade do serviço de matrícula

Um cenário de qualidade descreve um requisito de qualidade em seis partes. A formulação é de Bass, Clements e Kazman no capítulo 3 da 4ª edição de *Software Architecture in Practice*. As três primeiras partes são a fonte do estímulo, o estímulo e o artefato. As outras três são o ambiente, a resposta e a medida da resposta. A medida da resposta precisa ter número, unidade e critério de aprovação, para que o cenário possa ser verificado por teste ou por medição em produção. Os cenários abaixo partem dos requisitos de desempenho e de disponibilidade descritos em `docs/enunciado.md`. O cenário de reenvio de pedidos foi derivado desses requisitos e não consta do enunciado.

## Desempenho na abertura da matrícula

| Parte | Conteúdo |
| --- | --- |
| Fonte do estímulo | Alunos que renovam a matrícula pelo portal ou pelo aplicativo |
| Estímulo | 5.800 sessões simultâneas solicitando a inscrição em turmas |
| Artefato | Serviço de matrícula, com a chamada ao núcleo acadêmico pela camada anticorrupção |
| Ambiente | Operação normal, no primeiro dia da abertura da matrícula, às 08h00, nos 30 minutos seguintes |
| Resposta | O serviço registra a inscrição na turma, reserva a vaga e devolve a confirmação ao aluno |
| Medida da resposta | Percentil 95 do tempo de confirmação em até 4 segundos |

O percentil 95 fixa que no máximo 5% das confirmações passam de 4 segundos, garantia que a média não oferece. A verificação prevista é um teste de carga com o mesmo número de sessões simultâneas.

## Disponibilidade com o núcleo acadêmico degradado

| Parte | Conteúdo |
| --- | --- |
| Fonte do estímulo | Núcleo acadêmico, ou a camada anticorrupção diante dele |
| Estímulo | O núcleo fica lento ou deixa de responder durante a janela de matrícula |
| Artefato | Serviço de matrícula |
| Ambiente | Janela de matrícula, com a carga de pico |
| Resposta | O serviço continua respondendo. A consulta de turmas segue disponível, e a confirmação que depende do núcleo devolve erro dentro dos mesmos 4 segundos do cenário de desempenho, com mensagem que orienta o aluno a repetir o pedido |
| Medida da resposta | Serviço disponível em pelo menos 99,9% do tempo da janela de matrícula |

## Disponibilidade com a falha de uma instância do serviço

| Parte | Conteúdo |
| --- | --- |
| Fonte do estímulo | Infraestrutura de execução do serviço |
| Estímulo | Uma instância do serviço de matrícula para de responder |
| Artefato | Serviço de matrícula |
| Ambiente | Janela de matrícula, com a carga de pico |
| Resposta | As demais instâncias continuam atendendo, e as matrículas já confirmadas permanecem registradas |
| Medida da resposta | Nenhuma matrícula confirmada é perdida, e o tempo sem atendimento entra no limite de 0,1% da janela |

## Confirmação repetida pelo aluno

| Parte | Conteúdo |
| --- | --- |
| Fonte do estímulo | Aluno, ou o portal em nome dele |
| Estímulo | O mesmo pedido de matrícula é enviado mais de uma vez, por clique repetido ou por reenvio depois de tempo esgotado |
| Artefato | Serviço de matrícula |
| Ambiente | Janela de matrícula, com a carga de pico |
| Resposta | O serviço devolve a mesma confirmação para todos os envios do mesmo pedido |
| Medida da resposta | Zero matrículas duplicadas e zero vagas reservadas duas vezes para o mesmo pedido |

Este cenário não consta do enunciado e foi derivado do cenário de desempenho, porque o reenvio de pedidos aumenta sob carga de pico. O cenário precisa ser confirmado como requisito pelo responsável pelo serviço de matrícula na ACME.

## Pontos em aberto

- O enunciado não fixa limite de taxa de erro durante o pico. A medida do cenário de desempenho trata apenas do tempo. O teste de carga adota como suposição o limite de 0,1% de falhas. Esse limite deriva da meta de disponibilidade de 99,9%.
- Falta definir se o tempo de espera numa fila de admissão conta dentro dos 4 segundos.
- A base do percentual de disponibilidade, se o tempo corrido da janela ou apenas o horário de atendimento, precisa ser confirmada.

## Conferência dos cenários

Os cenários acima foram conferidos item a item com o enunciado antes do registro no repositório.

| Item conferido | Resultado |
| --- | --- |
| Os números dos cenários de desempenho e de disponibilidade vêm do enunciado | Conferido: 5.800 sessões, 4 segundos, percentil 95 e 99,9% |
| Cada medida da resposta tem número, unidade e critério de aprovação | Conferido nos quatro cenários |
| O número que descreve o evento está no estímulo, e não na medida | Conferido: as 5.800 sessões ficam no estímulo |
| Cenários sem origem no enunciado estão marcados | O cenário de confirmação repetida está marcado como derivado |
| A resposta do cenário de núcleo degradado é verificável | Corrigido: a primeira versão dizia que a confirmação "falha em tempo limitado", sem número. A resposta passou a usar o limite de 4 segundos do cenário de desempenho |
| O intervalo de 30 minutos do ambiente de pico tem origem | Corrigido: o intervalo vinha do caso ACME e não constava do enunciado, que foi completado com essa informação |
