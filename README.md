# QuemFaz

Sistema web de gestão de tarefas domésticas para famílias, desenvolvido para a disciplina de Infraestrutura e Serviços em Nuvem.

## Sobre o projeto

Dividir tarefas de casa costuma gerar atrito: alguém acha que faz mais que os outros, tarefas ficam esquecidas, e cobrar vira trabalho em si. O QuemFaz tira essa decisão do campo da opinião: qualquer membro cadastra uma tarefa com pontuação, idade mínima e horário-limite. Os membros elegíveis podem escolher livremente; se ninguém escolher a tempo, o sistema sorteia automaticamente entre quem pode fazê-la.

Pra evitar fraude, a conclusão de uma tarefa só é validada com a aprovação de outro membro (nunca de quem executou) — só então os pontos entram no placar da família.

Tecnicamente, é uma aplicação web na AWS com arquitetura de microsserviços orientada a eventos: login via Google (Cognito), regras de negócio em Lambda, dados no DynamoDB, notificações por email via SES e sorteio automático agendado pelo EventBridge Scheduler. Infraestrutura como código (IaC) e deploy automatizado via CI/CD.

## Como rodar

| Ambiente | Endereço |
|---|---|
| `prod` | https://quemfaz.negoci.online |
| `dev` | o link que aparece no fim do `make deploy` (`>>> Site no ar: ...`) |
| local | `make dev` → http://localhost:5173 (com Docker) |

Para subir o `dev`, na raiz do repositório (Linux ou macOS):

```bash
make          # instala o que faltar: Pulumi, uv, Node.js, AWS CLI e SAM
make deploy   # pulumi up no stack dev, com build do frontend
```

Se o Pulumi ainda não tiver login, o `make deploy` pede; se faltarem credenciais da AWS, avisa para rodar `aws configure`.

Quando aparecer `Do you want to perform this update?`, escolha `yes`.

Na AWS, o login é com a conta Google.

Roteiro para testar:

1. Entre com o Google e, no primeiro acesso, informe nome e idade.
2. Crie um núcleo e envie o código de convite para outra pessoa entrar.
3. Cadastre uma tarefa, escolha, marque como concluída e peça para a outra pessoa aprovar: os pontos aparecem no placar.
4. Para ver o sorteio, cadastre uma tarefa com horário-limite daqui a 2 minutos e não escolha: em até 5 minutos depois do prazo, alguém é sorteado e recebe um email.

Testes automáticos: `make test` (unitários) e `make test-integracao` (com Docker).

## Documentação

- [Infraestrutura e deploy](docs/infraestrutura.md)
- [Frontend: build, hospedagem e deploy](frontend/README.md)
- [Requisitos funcionais e não funcionais](docs/requisitos.md)
- [Regras de negócio](docs/regras-de-negocio.md)
- [Backend: API e banco de dados (AWS SAM)](aws-sam/README.md)
- [Documentação da API REST (OpenAPI)](docs/openapi.yaml)
- Casos de uso:
  - [UC01 · Autenticar-se](docs/casos-de-uso/caso-de-uso-1.md)
  - [UC02 · Criar núcleo familiar](docs/casos-de-uso/caso-de-uso-2.md)
  - [UC03 · Vincular membro ao núcleo](docs/casos-de-uso/caso-de-uso-3.md)
  - [UC04 · Cadastrar tarefa](docs/casos-de-uso/caso-de-uso-4.md)
  - [UC05 · Escolher tarefa](docs/casos-de-uso/caso-de-uso-5.md)
  - [UC06 · Sortear tarefa automaticamente](docs/casos-de-uso/caso-de-uso-6.md)
  - [UC07 · Marcar tarefa como concluída](docs/casos-de-uso/caso-de-uso-7.md)
  - [UC08 · Aprovar ou rejeitar conclusão](docs/casos-de-uso/caso-de-uso-8.md)
  - [UC09 · Visualizar placar](docs/casos-de-uso/caso-de-uso-9.md)

## Diagramas de blocos

![Diagrama de blocos](docs/diagramas-fluxogramas/diagrama-arquitetura.png)

## Modelagem de dados

![Modelagem de dados](docs/diagramas-fluxogramas/diagrama-dados.png)

## Fluxogramas do Sistema

### Núcleo
![Fluxograma Núcleo](docs/diagramas-fluxogramas/fluxograma-nucleo.png)

### Tarefas
![Fluxograma Tarefas](docs/diagramas-fluxogramas/fluxograma-tarefas.png)

### Aprovação
![Fluxograma Aprovação](docs/diagramas-fluxogramas/fluxograma-aprovacao.png)

### Placar
![Fluxograma Placar](docs/diagramas-fluxogramas/fluxograma-placar.png)

## Fluxogramas dos serviços AWS

### Entrega (Route53 + CloudFront + ACM)
![Fluxograma Entrega](docs/diagramas-fluxogramas/fluxograma-entrega.png)

### API Gateway
![Fluxograma API Gateway](docs/diagramas-fluxogramas/fluxograma-api-gateway.png)

### Cognito
![Fluxograma Cognito](docs/diagramas-fluxogramas/fluxograma-cognito.png)

### Agendador (EventBridge Scheduler)
![Fluxograma Agendador](docs/diagramas-fluxogramas/fluxograma-agendador.png)

### Lambda
![Fluxograma Lambda](docs/diagramas-fluxogramas/fluxograma-lambda.png)

### Dynamo DB
![Fluxograma Dynamo DB](docs/diagramas-fluxogramas/fluxograma-dynamodb.png)

### Notificações (SES)
![Fluxograma Notificações](docs/diagramas-fluxogramas/fluxograma-notificacoes.png)
