"""Ponto de entrada da API. Rodar com: uvicorn app.main:app --reload"""
from fastapi import Depends, FastAPI, HTTPException
from sqlalchemy import text
from sqlalchemy.orm import Session

from app import models
from app.database import engine, get_db
from app.routers import auth, categorias, clientes, pedidos, produtos

# Cria no banco as tabelas que ainda não existem
# (não altera tabelas que já existem: veja o aviso da etapa 2)
models.Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="API Loja de Roupas",
    description="API REST para gerenciar uma loja de roupas online.",
    version="0.1.0",
)

# Registra as rotas de cada arquivo da pasta routers
app.include_router(auth.router)
app.include_router(categorias.router)
app.include_router(produtos.router)
app.include_router(clientes.router)
app.include_router(pedidos.router)


@app.get("/")
def raiz():
    return {"mensagem": "API Loja de Roupas no ar", "docs": "/docs"}


@app.get("/health")
def health(db: Session = Depends(get_db)):
    """Confere se a API consegue falar com o banco."""
    try:
        db.execute(text("SELECT 1"))  # consulta mínima, só para testar a conexão
    except Exception:
        # 503 = serviço indisponível (o servidor está ok, mas depende de algo que caiu)
        raise HTTPException(status_code=503, detail="Banco de dados indisponível")
    return {"status": "ok", "banco": "conectado"}
