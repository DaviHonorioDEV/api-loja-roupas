"""Preparação dos testes: banco de teste separado e atalhos usados em todos os testes."""
import os

# Antes de importar a API: os testes usam um banco SQLite próprio,
# assim nunca mexem nos dados de verdade do PostgreSQL
os.environ["DATABASE_URL"] = "sqlite:///./teste.db"
os.environ.setdefault("SECRET_KEY", "chave-de-teste-com-pelo-menos-32-caracteres")

import pytest  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402

from app.database import Base, SessionLocal, engine  # noqa: E402
from app.main import app  # noqa: E402
from app.models import Usuario  # noqa: E402
from app.seguranca import gerar_hash  # noqa: E402


@pytest.fixture(autouse=True)
def banco_limpo():
    """Antes de CADA teste: apaga e recria as tabelas. Cada teste começa do zero."""
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    yield


@pytest.fixture
def client():
    """Um 'navegador falso' que faz requisições para a API sem ligar o servidor."""
    return TestClient(app)


@pytest.fixture
def auth(client):
    """Cria o admin, faz login e devolve o cabeçalho com o token."""
    db = SessionLocal()
    db.add(Usuario(username="admin", senha_hash=gerar_hash("segredo123")))
    db.commit()
    db.close()
    resposta = client.post("/auth/login", data={"username": "admin", "password": "segredo123"})
    return {"Authorization": f"Bearer {resposta.json()['access_token']}"}


@pytest.fixture
def produto(client, auth):
    """Cria uma categoria e um produto com 10 no estoque. Devolve o produto."""
    client.post("/categorias", json={"nome": "Camisetas"}, headers=auth)
    resposta = client.post(
        "/produtos",
        json={"nome": "Camiseta básica", "tamanho": "M", "preco": 49.9, "estoque": 10, "categoria_id": 1},
        headers=auth,
    )
    return resposta.json()


@pytest.fixture
def cliente(client, auth):
    """Cria a cliente Ana com endereço. Devolve a cliente."""
    endereco = {"rua": "Rua A", "numero": "10", "bairro": "Tijuca", "cidade": "Rio", "estado": "RJ", "cep": "20000000"}
    resposta = client.post("/clientes", json={"nome": "Ana", "email": "ana@email.com", "endereco": endereco}, headers=auth)
    return resposta.json()
