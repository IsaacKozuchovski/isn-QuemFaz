## Caso de Uso 03: Vincular Membro ao Núcleo

**Ator principal/primário:** Membro da família (já vinculado a um núcleo)

**Meta no contexto do projeto:** Permitir que um membro já existente convide e vincule novos membros ao núcleo familiar.

### Pré-condições:

O usuário deve estar autenticado e vinculado a um núcleo familiar.

### Fluxo principal / Cenários:

O sistema exibe o código de convite do núcleo, com a opção "Copiar".

O usuário copia o código e o compartilha com o novo membro.

O novo usuário se autentica no sistema (Caso de Uso 01).

O novo usuário seleciona "Entrar com um código de convite" e informa o código recebido.

O sistema vincula o novo usuário ao núcleo familiar.

### Exceções e Fluxos alternativos:

**Exceção 1 (Convite inválido):** Se o código informado não corresponder a nenhum núcleo, o sistema exibirá uma mensagem de erro e não realizará o vínculo.

**Exceção 2 (Já vinculado):** Se o novo usuário já pertencer a um núcleo familiar, o sistema exibirá uma mensagem informando que não é possível entrar em outro núcleo e não realizará o vínculo.

**Prioridade:** Alta

**Frequência de uso:** Baixa

**Canal de interação com atores primário e secundários:** Interface Web.

![Diagrama](../diagramas-fluxogramas/diagrama-caso-de-uso-3.png)
