# Enunciado do serviço de matrícula da ACME

## Contexto da solução ACME

A ACME é uma instituição de ensino com 38.400 alunos ativos. O núcleo do sistema acadêmico foi escrito em COBOL e roda sob o monitor de transações CICS, com banco Oracle. A solução de modernização mantém esse núcleo sem alteração de código e coloca à frente dele serviços novos. O portal e o aplicativo do aluno acessam esses serviços por meio de um *gateway* de APIs, o ponto único de entrada que encaminha cada requisição ao serviço responsável. Entre o núcleo e os serviços novos fica uma camada anticorrupção, que oferece operações simples por meio de uma fachada. Ela traduz os conceitos do modelo novo para os conceitos do núcleo, de modo que o modelo de dados do legado não contamine o código novo.

## Recorte do contêiner

No modelo C4 de Simon Brown, contêiner é uma unidade executável ou de armazenamento de dados que precisa estar em execução para o sistema funcionar. Aplicações web, serviços e bancos de dados são exemplos de contêiner. Este projeto trata de um único contêiner da solução ACME, o serviço de matrícula. A partir dele, o projeto desce para os níveis de componentes e de código.

| Elemento | Situação neste projeto |
| --- | --- |
| Serviço de matrícula | Construído neste repositório |
| Portal e aplicativo do aluno | Representados pelas requisições HTTP dos testes e do teste de carga |
| *Gateway* de APIs | Fora do recorte. O serviço é chamado diretamente nos testes |
| Camada anticorrupção diante do núcleo COBOL | Existe na solução ACME. Aqui ela é substituída por um adaptador simulado com o mesmo contrato da fachada |
| Núcleo acadêmico em COBOL | Fora do recorte. Seus dados de aluno e de turma são simulados em memória |

O serviço de matrícula tem três responsabilidades. Ele publica as turmas ofertadas no período, verifica se o aluno pode se inscrever em cada turma e confirma a inscrição, reservando a vaga.

## Requisitos de qualidade

O requisito de desempenho trata da abertura do período de matrícula. Às 08h00 do primeiro dia, o serviço precisa atender 5.800 sessões simultâneas e confirmar cada matrícula em até 4 segundos para 95% das requisições. O pico é medido nos 30 minutos seguintes à abertura. A ordem de chegada define a prioridade de vaga em turma com lotação esgotada. Por isso o percentil 95 do tempo de confirmação decide se a inscrição do aluno é aceita antes que a vaga acabe. A medição atual do sistema legado nessa situação é de 11,8 segundos no percentil 95. A taxa de erro medida na mesma situação é de 6,3%.

O requisito de disponibilidade exige que o serviço fique disponível em 99,9% do tempo durante a janela de matrícula. O incidente mais grave registrado pela ACME na abertura da matrícula durou 260 minutos e teve como causa o esgotamento das tarefas concorrentes do monitor CICS do núcleo.

## Restrições

O código do núcleo COBOL não pode ser alterado até o fim da cláusula de exclusividade do contrato de manutenção. Todo acesso do serviço ao núcleo passa pela camada anticorrupção. O serviço não abre conexão com o banco Oracle do núcleo em nenhum caso.

## Fora do escopo

Autenticação do aluno, cálculo da parcela financeira pelo módulo de bolsas e descontos, cancelamento de matrícula e integração com o ambiente virtual de aprendizagem ficam fora deste projeto. Eles existem na solução ACME e não alteram as decisões de arquitetura tratadas aqui.
