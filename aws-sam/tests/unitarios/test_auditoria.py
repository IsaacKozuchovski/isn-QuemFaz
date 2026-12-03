import json


def registros(capsys):
    linhas = capsys.readouterr().out.splitlines()
    return [r for r in (json.loads(l) for l in linhas if l.startswith("{")) if r.get("tipo") == "auditoria"]


def operacoes(capsys):
    return [r["operacao"] for r in registros(capsys)]


def test_registro_tem_os_campos_basicos(api, capsys):
    api.login("ana", "Ana", 30)
    [registro] = registros(capsys)
    assert registro["operacao"] == "cadastrar_membro"
    assert registro["membroId"] == "ana"
    assert registro["horario"].endswith("+00:00")


def test_nao_registra_email_do_membro(api, capsys):
    api.login("ana", "Ana", 30)
    assert "ana@teste" not in capsys.readouterr().out


def login_cognito(api, sub, auth_time, corpo=None):
    evento = {
        "requestContext": {"authorizer": {"jwt": {"claims": {"sub": sub, "auth_time": auth_time}}}},
        "headers": {},
        "body": json.dumps(corpo) if corpo else None,
    }
    return api.handler("login").handler(evento, None)["statusCode"]


def test_nova_entrada_no_site_registra_login(api, capsys):
    login_cognito(api, "ana", "1000", {"nome": "Ana", "idade": 30})
    capsys.readouterr()
    assert login_cognito(api, "ana", "2000") == 200
    [registro] = registros(capsys)
    assert registro["operacao"] == "login"
    assert registro["membroId"] == "ana"


def test_recarregar_na_mesma_sessao_nao_registra(api, capsys):
    login_cognito(api, "ana", "1000", {"nome": "Ana", "idade": 30})
    login_cognito(api, "ana", "2000")
    capsys.readouterr()
    login_cognito(api, "ana", "2000")
    login_cognito(api, "ana", "2000")
    assert operacoes(capsys) == []


def test_cadastro_nao_registra_login_em_dobro(api, capsys):
    login_cognito(api, "ana", "1000", {"nome": "Ana", "idade": 30})
    login_cognito(api, "ana", "1000")
    assert operacoes(capsys) == ["cadastrar_membro"]


def test_sem_cognito_recarregar_nao_registra(api, capsys):
    api.login("ana", "Ana", 30)
    capsys.readouterr()
    api.login("ana")
    assert operacoes(capsys) == []


def test_fluxo_completo_registra_cada_operacao(api, capsys):
    api.login("ana", "Ana", 30)
    api.login("bia", "Bia", 12)
    _, nucleo = api.criar_nucleo("ana")
    api.entrar_nucleo("bia", nucleo["nucleoId"])
    _, tarefa = api.criar_tarefa("ana", pontos=10)
    api.escolher("bia", tarefa["tarefaId"])
    api.concluir("bia", tarefa["tarefaId"])
    api.aprovar("ana", tarefa["tarefaId"])

    assert operacoes(capsys) == [
        "cadastrar_membro",
        "cadastrar_membro",
        "criar_nucleo",
        "entrar_nucleo",
        "criar_tarefa",
        "escolher_tarefa",
        "concluir_tarefa",
        "aprovar_tarefa",
    ]


def test_aprovacao_registra_responsavel_e_pontos(api, familia, capsys):
    _, tarefa = api.criar_tarefa("ana", pontos=10)
    api.escolher("bia", tarefa["tarefaId"])
    api.concluir("bia", tarefa["tarefaId"])
    capsys.readouterr()
    api.aprovar("ana", tarefa["tarefaId"])

    [registro] = registros(capsys)
    assert registro["membroId"] == "ana"
    assert registro["responsavel"] == "bia"
    assert registro["pontos"] == 10
    assert registro["nucleoId"] == familia


def test_rejeicao_registra_sem_pontos(api, familia, capsys):
    _, tarefa = api.criar_tarefa("ana", pontos=10)
    api.escolher("bia", tarefa["tarefaId"])
    api.concluir("bia", tarefa["tarefaId"])
    capsys.readouterr()
    api.aprovar("ana", tarefa["tarefaId"], aprovado=False)

    [registro] = registros(capsys)
    assert registro["operacao"] == "rejeitar_tarefa"
    assert registro["pontos"] == 0


def test_operacao_recusada_nao_registra(api, familia, capsys):
    _, tarefa = api.criar_tarefa("ana")
    capsys.readouterr()
    assert api.concluir("bia", tarefa["tarefaId"])[0] == 409
    assert operacoes(capsys) == []


def test_sorteio_registra_o_sorteado(api, familia, capsys):
    _, tarefa = api.criar_tarefa("ana", idadeMinima=18)
    api.tabelas.tarefas.update_item(
        Key={"nucleoId": familia, "tarefaId": tarefa["tarefaId"]},
        UpdateExpression="SET horarioLimite = :h",
        ExpressionAttributeValues={":h": "2000-01-01T00:00:00+00:00"},
    )
    capsys.readouterr()
    api.sortear()

    [registro] = registros(capsys)
    assert registro["operacao"] == "sortear_tarefa"
    assert registro["membroId"] == "ana"
    assert registro["tarefaId"] == tarefa["tarefaId"]
    assert registro["candidatos"] == 1
