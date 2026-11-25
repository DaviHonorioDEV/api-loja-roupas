"""Testes de pedidos (etapa 5)."""


def criar_pedido(client, auth, cliente_id, itens):
    return client.post("/pedidos", json={"cliente_id": cliente_id, "itens": itens}, headers=auth)


def estoque(client, produto_id):
    return client.get(f"/produtos/{produto_id}").json()["estoque"]


def test_pedido_baixa_estoque_e_calcula_total(client, auth, produto, cliente):
    resposta = criar_pedido(client, auth, cliente["id"], [{"produto_id": produto["id"], "quantidade": 2}])
    assert resposta.status_code == 201
    assert resposta.json()["total"] == 99.8  # 2 x 49,90
    assert estoque(client, produto["id"]) == 8  # 10 - 2


def test_estoque_insuficiente_da_409(client, auth, produto, cliente):
    resposta = criar_pedido(client, auth, cliente["id"], [{"produto_id": produto["id"], "quantidade": 50}])
    assert resposta.status_code == 409


def test_transacao_nao_salva_nada_se_um_item_falhar(client, auth, produto, cliente):
    itens = [
        {"produto_id": produto["id"], "quantidade": 2},  # este tem estoque
        {"produto_id": 999, "quantidade": 1},  # este não existe
    ]
    assert criar_pedido(client, auth, cliente["id"], itens).status_code == 404
    assert estoque(client, produto["id"]) == 10  # tudo ou nada: o estoque não mudou


def test_preco_fica_congelado(client, auth, produto, cliente):
    pedido = criar_pedido(client, auth, cliente["id"], [{"produto_id": produto["id"], "quantidade": 1}]).json()
    client.patch(f"/produtos/{produto['id']}", json={"preco": 99}, headers=auth)
    assert client.get(f"/pedidos/{pedido['id']}").json()["itens"][0]["preco_unitario"] == 49.9


def test_cancelar_devolve_estoque_e_nao_cancela_duas_vezes(client, auth, produto, cliente):
    pedido = criar_pedido(client, auth, cliente["id"], [{"produto_id": produto["id"], "quantidade": 3}]).json()
    assert client.patch(f"/pedidos/{pedido['id']}/cancelar", headers=auth).status_code == 200
    assert estoque(client, produto["id"]) == 10  # 7 + 3
    assert client.patch(f"/pedidos/{pedido['id']}/cancelar", headers=auth).status_code == 409


def test_cliente_com_pedido_nao_apaga(client, auth, produto, cliente):
    criar_pedido(client, auth, cliente["id"], [{"produto_id": produto["id"], "quantidade": 1}])
    assert client.delete(f"/clientes/{cliente['id']}", headers=auth).status_code == 409
