# Infraestrutura e deploy

Toda a infraestrutura do QuemFaz na AWS é criada pelo Pulumi ([pulumi/__main__.py](../pulumi/__main__.py)).

## CI/CD (GitHub Actions)

- **CI** ([ci.yml](../.github/workflows/ci.yml)): a cada PR e push no `main`, roda os testes unitários e de integração e o build do frontend.
- **CD** ([cd.yml](../.github/workflows/cd.yml)): depois que o CI passa no `main`, faz o deploy do `dev` e, se der certo, do `prod`. Para repetir o deploy de um ambiente: **Actions → CD → Run workflow**.

## Base de usuários

A base de usuários fica em duas partes:

- **Cognito (user pool `quemfaz-<stack>`):** guarda as contas e faz o login. A única forma de entrar é com a conta Google (provedor externo). Não existe cadastro com senha própria. O site recebe um token do Cognito, e o API Gateway só aceita requisições com token válido.
- **Tabela `Membros` (DynamoDB):** guarda os dados do QuemFaz de cada pessoa: nome, idade, núcleo, pontos e email. A ligação com o Cognito é o `membroId`, que é o identificador (`sub`) da conta no Cognito. No primeiro acesso, o site pede nome e idade e cria o membro (`POST /login`).

## Sorteio e emails

A cada 5 minutos, o sistema sorteia as tarefas que ninguém escolheu até o horário-limite (UC06) e avisa o sorteado por email. Quando alguém marca uma tarefa como concluída (UC07), os demais membros do núcleo recebem um email pedindo a aprovação. Os emails são enviados por `nao-responda@quemfaz.negoci.online` (configurado em `remetente` no stack).

O subdomínio é verificado no SES pelo próprio Pulumi (DKIM), e a conta já saiu do sandbox: os emails chegam para qualquer usuário cadastrado.

## Logs e auditoria

Cada Lambda grava seus logs no CloudWatch, no grupo `/quemfaz/<stack>/<função>`. Os logs ficam guardados por 90 dias no `prod` e 14 dias no `dev`.

As operações críticas geram uma linha de auditoria em JSON, com `"tipo": "auditoria"`, a operação, quem fez (`membroId`), o horário (UTC) e os ids envolvidos. O email e o nome das pessoas não são registrados.

| Operação | Quando |
|---|---|
| `cadastrar_membro` | primeiro login (nome e idade) |
| `login` | cada nova entrada no site com o Google (recarregar a página na mesma sessão não conta) |
| `criar_nucleo` / `entrar_nucleo` | criar um núcleo / entrar com o código de convite |
| `criar_tarefa` | nova tarefa cadastrada |
| `escolher_tarefa` / `concluir_tarefa` | membro escolhe / marca como concluída |
| `aprovar_tarefa` / `rejeitar_tarefa` | aprovação (com os pontos creditados) ou rejeição |
| `sortear_tarefa` | sorteio automático depois do horário-limite |

Só as operações que dão certo são registradas.

Os registros podem ser analisados no CloudWatch Logs Insights: o Pulumi cria a consulta salva `QuemFaz/<stack>/auditoria`, que lista os registros de todas as funções.

## Produção (subdomínio)

O stack `prod` publica o site em `quemfaz.negoci.online` (definido em `pulumi/Pulumi.prod.yaml`), com HTTPS. O subdomínio tem a própria zona DNS na nossa conta AWS, e o dono de `negoci.online` delegou o subdomínio para os servidores de nome (NS) dessa zona. O deploy da prod é feito automaticamente a cada merge na `main` (GitHub Actions).

**Certificado digital:** o HTTPS usa um certificado do ACM para `quemfaz.negoci.online`, criado pelo Pulumi na região `us-east-1` (exigência do CloudFront). A validação é por DNS: o Pulumi cria o CNAME de validação na zona (veja a tabela abaixo), e a AWS renova o certificado automaticamente.

### RRs DNS

Todos os registros da zona `quemfaz.negoci.online` são criados pelo Pulumi (Route 53):

| Tipo | Nome | Para que serve |
|---|---|---|
| NS e SOA | `quemfaz.negoci.online` | Servidores de nome da zona, criados com ela. O dono de `negoci.online` aponta um NS para eles (delegação) |
| A e AAAA (alias) | `quemfaz.negoci.online` | Levam o domínio ao CloudFront, em IPv4 e IPv6 |
| CNAME | `_<token>.quemfaz.negoci.online` | Validação do certificado HTTPS no ACM |
| CNAME (3) | `<token>._domainkey.quemfaz.negoci.online` | DKIM: autoriza o SES a enviar emails pelo domínio |
