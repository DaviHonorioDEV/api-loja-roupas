"""Testes de categorias e produtos (etapa 4)."""


def test_nome_de_categoria_repetido_da_409(client, auth):
    client.post("/categorias", json={"nome": "Camisetas"}, headers=auth)
    resposta = client.post("/categorias", json={"nome": "Camisetas"}, headers=auth)
    assert resposta.status_code == 409


def test_preco_negativo_da_422(client, auth):
    client.post("/categorias", json={"nome": "Camisetas"}, headers=auth)
    dados = {"nome": "Camiseta", "tamanho": "M", "preco": -5, "categoria_id": 1}
    assert client.post("/produtos", json=dados, headers=auth).status_code == 422


def test_produto_inexistente_da_404(client):
    assert client.get("/produtos/999").status_code == 404


def test_patch_muda_so_o_preco(client, auth, produto):
    resposta = client.patch(f"/produtos/{produto['id']}", json={"preco": 59.9}, headers=auth)
    assert resposta.json()["preco"] == 59.9
    assert resposta.json()["nome"] == "Camiseta básica"  # o resto não mudou


def test_filtro_por_tamanho_minusculo(client, produto):
    resposta = client.get("/produtos?tamanho=m")
    assert len(resposta.json()) == 1


def test_categoria_com_produtos_nao_apaga(client, auth, produto):
    assert client.delete("/categorias/1", headers=auth).status_code == 409
