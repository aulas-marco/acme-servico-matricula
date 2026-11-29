# Monolito modular como estilo interno do serviço de matrícula

Data: 29/11/2026

## Situação

Aceita.

## Contexto

O serviço de matrícula é um contêiner da solução ACME e precisa atender dois requisitos de qualidade descritos em `docs/cenarios-qualidade.md`. O primeiro é confirmar a matrícula em até 4 segundos para 95% das requisições, com 5.800 sessões simultâneas na abertura do período. O segundo é ficar disponível em 99,9% do tempo da janela de matrícula, inclusive quando o núcleo acadêmico fica lento ou indisponível.

O serviço tem três responsabilidades com regras e ritmos de mudança diferentes. A oferta de turmas muda a cada período letivo, enquanto as regras de elegibilidade mudam por decisão da Pró-Reitoria de Graduação. A confirmação da matrícula concentra a carga do pico e depende da oferta e da elegibilidade. A elegibilidade depende do núcleo acadêmico, consultado pela camada anticorrupção por meio de uma chamada que consome a maior parte do orçamento de 4 segundos da confirmação.

O tamanho da equipe que mantém o serviço não consta do enunciado. Esta decisão supõe uma única equipe responsável pelos três módulos, situação em que cada unidade implantável a mais acrescenta esteira, monitoramento e plano de capacidade próprios a cargo das mesmas pessoas.

## Decisão

O serviço de matrícula é implementado como um monolito modular, isto é, uma única unidade implantável dividida em módulos com fronteiras explícitas. Os módulos são oferta, elegibilidade e matrícula. Cada módulo publica um contrato e os demais módulos dependem apenas desse contrato. A matrícula depende da oferta e da elegibilidade, que não dependem uma da outra. As fronteiras são verificadas automaticamente por contratos de dependência entre módulos, executados a cada alteração do código.

## Opções descartadas

| Opção | Motivo do descarte |
| --- | --- |
| Monolito em camadas técnicas, com apresentação, negócio e dados, sem fronteiras entre as responsabilidades | As regras de oferta, de elegibilidade e de matrícula ficariam misturadas na mesma camada de negócio, sem verificação que impeça o acoplamento. A extração futura de uma responsabilidade exigiria reescrita |
| Três microsserviços, um por responsabilidade, cada um com implantação e dados próprios | A confirmação passaria a fazer duas chamadas de rede adicionais dentro do orçamento de 4 segundos, já consumido em grande parte pela chamada ao núcleo. A equipe teria três unidades para implantar, monitorar e dimensionar para o pico |
| Separar apenas a confirmação da matrícula em serviço próprio, mantendo oferta e elegibilidade juntas | Resolve a escala independente da confirmação, mas mantém a chamada de rede entre a confirmação e a elegibilidade no caminho crítico. A escala independente pode ser obtida depois, extraindo o módulo de matrícula, porque a fronteira já está verificada |

## Consequências

- As chamadas entre módulos acontecem no mesmo processo e não têm latência de rede. O orçamento de 4 segundos fica disponível para a chamada ao núcleo e para as táticas de desempenho.
- O serviço escala como uma unidade. O pico de matrícula exige mais instâncias do serviço inteiro, inclusive do módulo de oferta, que tem carga menor.
- Para que várias instâncias atendam juntas, o estado das matrículas precisa sair da memória do processo para um armazenamento compartilhado. Este repositório mantém o estado em memória, o que impede o cenário de falha de uma instância.
- Os contratos de dependência entre módulos passam a ser função de adequação da arquitetura. Uma importação que atravesse a fronteira quebra a verificação antes da integração do código.
- A extração de um módulo para serviço próprio continua possível, porque o contrato publicado de cada módulo já define a interface que viraria a interface remota.

## Referências

- Michael Nygard. *Documenting Architecture Decisions*. Relevance, 15/11/2011. Texto de origem do formato usado neste registro.
- Len Bass, Paul Clements e Rick Kazman. *Software Architecture in Practice*, 4ª edição. Addison-Wesley, 2021.
- Mark Richards e Neal Ford. *Fundamentals of Software Architecture*. O'Reilly, 2020.
