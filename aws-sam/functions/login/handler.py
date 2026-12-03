from comum import auditar, claims, corpo, erro, membro_id, membros, resposta


def _registrar_login(event, membro):
    sessao = claims(event).get("auth_time")
    if not sessao or str(sessao) == membro.get("ultimoLogin"):
        return
    membros.update_item(
        Key={"membroId": membro["membroId"]},
        UpdateExpression="SET ultimoLogin = :s",
        ExpressionAttributeValues={":s": str(sessao)},
    )
    membro["ultimoLogin"] = str(sessao)
    auditar("login", membro["membroId"])


def handler(event, context):
    mid = membro_id(event)
    if not mid:
        return erro(401, "Usuário não identificado")

    existente = membros.get_item(Key={"membroId": mid}).get("Item")
    if existente:
        _registrar_login(event, existente)
        return resposta(200, existente)

    dados = corpo(event)
    if dados is None:
        return erro(400, "JSON inválido")
    idade = dados.get("idade")
    if not dados.get("nome") or type(idade) is not int or idade < 0:
        return erro(400, "nome e idade (inteiro >= 0) são obrigatórios")

    membro = {
        "membroId": mid,
        "nome": dados["nome"],
        "email": claims(event).get("email") or dados.get("email", ""),
        "idade": dados["idade"],
        "pontos": 0,
    }
    sessao = claims(event).get("auth_time")
    if sessao:
        membro["ultimoLogin"] = str(sessao)
    membros.put_item(Item=membro)
    auditar("cadastrar_membro", mid, idade=membro["idade"])
    return resposta(201, membro)
