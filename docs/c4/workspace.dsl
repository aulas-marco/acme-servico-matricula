/*
 * Modelo C4 do serviço de matrícula da ACME, nos níveis de contexto,
 * contêiner e componente. O recorte é o do enunciado: só o serviço de
 * matrícula é construído neste repositório, e os demais elementos existem
 * na solução ACME.
 */
workspace "Serviço de matrícula da ACME" "Modelo C4 do contêiner construído no projeto prático" {

    !identifiers hierarchical

    model {
        aluno = person "Aluno" "Aluno que renova a matrícula na abertura do período, pelo portal ou pelo aplicativo"

        academico = softwareSystem "Sistema acadêmico da ACME" "Solução de modernização: serviços novos à frente do núcleo COBOL" {
            canais = container "Portal e aplicativo do aluno" "Interfaces de uso do aluno" "Web e aplicativo móvel"
            gateway = container "Gateway de APIs" "Ponto único de entrada que encaminha cada requisição ao serviço responsável" "Gateway de APIs"

            matricula = container "Serviço de matrícula" "Publica as turmas, verifica a elegibilidade e confirma a matrícula" "Python 3.12, FastAPI" {
                principal = component "Raiz de composição" "Cria os módulos, liga os contratos e publica as rotas HTTP" "principal.py"
                moduloMatricula = component "Módulo de matrícula" "Confirma a inscrição com fila limitada e chave de idempotência" "matricula/"
                moduloOferta = component "Módulo de oferta" "Turmas ofertadas, cache da descrição e controle de vagas" "oferta/"
                moduloElegibilidade = component "Módulo de elegibilidade" "Situação do aluno e pré-requisitos, com tempo limite na chamada ao núcleo" "elegibilidade/"
            }

            acl = container "Camada anticorrupção" "Fachada, tradutor e adaptador diante do núcleo. Simulada neste repositório" "Fachada de serviços"
            nucleo = container "Núcleo acadêmico" "Programas COBOL sob o monitor CICS, sem alteração de código" "COBOL, CICS"
            banco = container "Banco do núcleo" "Dados acadêmicos do núcleo" "Oracle" {
                tags "Banco"
            }
        }

        aluno -> academico.canais "Consulta turmas e pede a matrícula"
        academico.canais -> academico.gateway "Envia as requisições" "HTTPS"
        academico.gateway -> academico.matricula "Encaminha consultas de turma e pedidos de matrícula" "HTTPS, JSON"
        academico.matricula -> academico.acl "Consulta a situação acadêmica do aluno" "HTTPS, JSON"
        academico.acl -> academico.nucleo "Chama a transação existente" "CICS"
        academico.nucleo -> academico.banco "Lê e grava" "SQL"

        academico.gateway -> academico.matricula.principal "Encaminha as requisições HTTP" "HTTPS, JSON"
        academico.matricula.principal -> academico.matricula.moduloMatricula "Publica as rotas de matrícula"
        academico.matricula.principal -> academico.matricula.moduloOferta "Publica as rotas de oferta"
        academico.matricula.principal -> academico.matricula.moduloElegibilidade "Cria o verificador e liga a fachada do núcleo"
        academico.matricula.moduloMatricula -> academico.matricula.moduloOferta "Obtém a turma e reserva a vaga" "contrato de oferta"
        academico.matricula.moduloMatricula -> academico.matricula.moduloElegibilidade "Verifica a elegibilidade do aluno" "contrato de elegibilidade"
        academico.matricula.moduloElegibilidade -> academico.acl "Consulta a situação acadêmica" "HTTPS, JSON"
    }

    views {
        systemContext academico "Contexto" "Nível de contexto: o aluno e o sistema acadêmico da ACME" {
            include *
            autolayout tb
        }

        container academico "Conteineres" "Nível de contêiner: o serviço de matrícula na solução ACME" {
            include *
            autolayout tb
        }

        component academico.matricula "Componentes" "Nível de componente: os módulos do serviço de matrícula" {
            include *
            autolayout tb
        }

        styles {
            element "Person" {
                shape Person
            }
            element "Banco" {
                shape Cylinder
            }
        }
    }
}
