# Cenários de qualidade do serviço de matrícula

> **Repositório do projeto:** https://github.com/aulas-marco/acme-servico-matricula. O estado do código ao fim desta etapa está na marca `02-cenarios`. Para obtê-lo, execute `git clone https://github.com/aulas-marco/acme-servico-matricula.git`, entre na pasta `acme-servico-matricula` e execute `git checkout 02-cenarios`.

## Pergunta de arquitetura

Como transformar os requisitos de desempenho e de disponibilidade do enunciado em cenários que um teste ou uma medição consiga aprovar ou reprovar?

## Contexto em diagrama

O serviço de matrícula é um dos contêineres da solução ACME e fica entre o *gateway* de APIs e a camada anticorrupção diante do núcleo COBOL. A visão de contêineres desta etapa é a mesma da etapa anterior.

![Visão de contêineres da solução ACME com o serviço de matrícula em destaque](figuras/solucao-conteineres.svg)

O recorte desta etapa coloca sobre a solução as seis partes do cenário de desempenho. O aluno é a fonte do estímulo e as 5.800 sessões simultâneas são o estímulo. O artefato é o serviço de matrícula junto com a camada anticorrupção, porque a chamada ao núcleo faz parte do tempo de confirmação.

![Cenário de desempenho sobre a solução ACME com as seis partes do cenário em um quadro](figuras/02-cenarios-desempenho.svg)

## Conceitos e onde estão no repositório

Esta etapa não altera código. Os conceitos ficam no documento de cenários e numa frase acrescentada ao enunciado, que os trechos abaixo mostram no lugar exato. O código continua o mesmo da etapa anterior, com um teste aprovado e um contrato mantido.

### Cenário de qualidade em seis partes

Bass, Clements e Kazman descrevem um requisito de qualidade como um cenário em seis partes, listadas abaixo na ordem do documento de cenários.

- Fonte do estímulo.
- Estímulo.
- Artefato.
- Ambiente.
- Resposta.
- Medida da resposta.

O requisito de desempenho do enunciado foi escrito como o cenário abaixo, em que o número que descreve o evento fica no estímulo.

[`cenarios-qualidade.md`](../../docs/cenarios-qualidade.md#L5-L16)

```markdown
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
```

O artefato inclui a chamada ao núcleo pela camada anticorrupção, porque essa chamada consome parte do tempo de confirmação. A última frase do trecho indica a verificação que o cenário exige, que é um teste de carga com o mesmo número de sessões construído na etapa do teste de carga.

### Medida da resposta e percentil 95

A medida da resposta é o critério que permite dizer se a resposta do sistema foi suficiente. Para que o cenário possa ser verificado por teste ou por medição em produção, a medida precisa ter número, unidade e critério de aprovação. O percentil 95 é o valor abaixo do qual ficam 95% das medições, de modo que a meta de percentil 95 em até 4 segundos admite no máximo 5% de confirmações mais lentas.

O cenário de núcleo degradado traz uma correção feita na conferência. A primeira versão da resposta dizia que a confirmação falha em tempo limitado sem informar o tempo. A resposta passou a usar o limite de 4 segundos do cenário de desempenho.

[`cenarios-qualidade.md`](../../docs/cenarios-qualidade.md#L18-L27)

```markdown
## Disponibilidade com o núcleo acadêmico degradado

| Parte | Conteúdo |
| --- | --- |
| Fonte do estímulo | Núcleo acadêmico, ou a camada anticorrupção diante dele |
| Estímulo | O núcleo fica lento ou deixa de responder durante a janela de matrícula |
| Artefato | Serviço de matrícula |
| Ambiente | Janela de matrícula, com a carga de pico |
| Resposta | O serviço continua respondendo. A consulta de turmas segue disponível, e a confirmação que depende do núcleo devolve erro dentro dos mesmos 4 segundos do cenário de desempenho, com mensagem que orienta o aluno a repetir o pedido |
| Medida da resposta | Serviço disponível em pelo menos 99,9% do tempo da janela de matrícula |
```

### Número de requisito com origem no enunciado

O intervalo de 30 minutos do ambiente de pico vinha do caso ACME e não constava do enunciado. A conferência completou o enunciado com essa informação para que o enunciado continue como referência única dos números do projeto.

[`enunciado.md`](../../docs/enunciado.md#L23)

```markdown
O requisito de desempenho trata da abertura do período de matrícula. Às 08h00 do primeiro dia, o serviço precisa atender 5.800 sessões simultâneas e confirmar cada matrícula em até 4 segundos para 95% das requisições. O pico é medido nos 30 minutos seguintes à abertura. A ordem de chegada define a prioridade de vaga em turma com lotação esgotada. Por isso o percentil 95 do tempo de confirmação decide se a inscrição do aluno é aceita antes que a vaga acabe. A medição atual do sistema legado nessa situação é de 11,8 segundos no percentil 95. A taxa de erro medida na mesma situação é de 6,3%.
```

A frase acrescentada é "O pico é medido nos 30 minutos seguintes à abertura". A comparação entre as duas marcas mostra a mudança no enunciado.

```bash
git diff 01-contexto 02-cenarios -- docs/enunciado.md
```

### Cenário derivado e pontos em aberto

Cenário derivado é o cenário deduzido de outro cenário sem constar do enunciado. Ele continua sendo uma proposta até que o responsável pelo serviço o confirme como requisito. A confirmação repetida pelo aluno foi derivada do cenário de desempenho porque o reenvio de pedidos aumenta sob carga de pico.

[`cenarios-qualidade.md`](../../docs/cenarios-qualidade.md#L40-L51)

```markdown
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
```

As perguntas que o enunciado não responde ficaram registradas como pontos em aberto, sem resposta presumida.

[`cenarios-qualidade.md`](../../docs/cenarios-qualidade.md#L53-L57)

```markdown
## Pontos em aberto

- O enunciado não fixa limite de taxa de erro durante o pico. A medida do cenário de desempenho trata apenas do tempo.
- Falta definir se o tempo de espera numa fila de admissão conta dentro dos 4 segundos.
- A base do percentual de disponibilidade, se o tempo corrido da janela ou apenas o horário de atendimento, precisa ser confirmada.
```

O comando `git diff --stat 01-contexto 02-cenarios` mostra os três arquivos alterados nesta etapa. São o README, o enunciado e o documento novo de cenários.

## Artefatos ligados

Os cenários de qualidade estão em [cenarios-qualidade.md](../cenarios-qualidade.md) e os números de que eles dependem estão no [enunciado](../enunciado.md). O [README](../../README.md) passou a listar o documento de cenários na estrutura do repositório. O cenário de desempenho é a entrada do registro de decisão arquitetural e do modelo C4 nas etapas seguintes.

## Verificação da etapa

A conferência começa pela medida da resposta de cada cenário e depois compara cada número com o enunciado. O resultado também está registrado no fim de [cenarios-qualidade.md](../cenarios-qualidade.md).

| Item conferido | Resultado nesta marca |
| --- | --- |
| Os números dos cenários vêm do enunciado | Conferido para 5.800 sessões, 4 segundos, percentil 95 e 99,9% |
| Cada medida da resposta tem número, unidade e critério de aprovação | Conferido nos quatro cenários |
| O número que descreve o evento fica no estímulo | Conferido com as 5.800 sessões no estímulo |
| O cenário sem origem no enunciado está marcado | O cenário de confirmação repetida está marcado como derivado |
| A resposta do cenário de núcleo degradado é verificável | Corrigido com o limite de 4 segundos do cenário de desempenho |
| O intervalo de 30 minutos do ambiente de pico tem origem | Corrigido com o acréscimo do intervalo ao enunciado |

## Referências

- Len Bass, Paul Clements e Rick Kazman. *Software Architecture in Practice*. 4ª edição. Addison-Wesley, 2021.
