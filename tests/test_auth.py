"""Testes do login (etapa 6)."""


def test_ver_sem_login_funciona(client):
    assert client.get("/produtos").status_code == 200


def test_criar_sem_login_da_401(client):
    assert client.post("/categorias", json={"nome": "Camisetas"}).status_code == 401


def test_login_com_senha_errada_da_401(client, auth):
    resposta = client.post("/auth/login", data={"username": "admin", "password": "errada"})
    assert resposta.status_code == 401
    assert resposta.json()["detail"] == "Usuário ou senha incorretos"


def test_usuario_inexistente_da_mesma_mensagem(client, auth):
    resposta = client.post("/auth/login", data={"username": "ninguem", "password": "qualquer"})
    assert resposta.json()["detail"] == "Usuário ou senha incorretos"


def test_criar_com_login_funciona(client, auth):
    assert client.post("/categorias", json={"nome": "Camisetas"}, headers=auth).status_code == 201


def test_token_falso_da_401(client):
    falso = {"Authorization": "Bearer token-inventado"}
    assert client.post("/categorias", json={"nome": "Calças"}, headers=falso).status_code == 401


def test_senha_fica_com_hash(auth):
    from app.database import SessionLocal
    from app.models import Usuario

    db = SessionLocal()
    admin = db.query(Usuario).first()
    db.close()
    assert admin.senha_hash != "segredo123"  # nunca a senha pura
    assert admin.senha_hash.startswith("$2b$")  # formato do bcrypt
