"""Conexão com o PostgreSQL usando SQLAlchemy."""
from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, sessionmaker

from app.config import DATABASE_URL

# engine: a "ponte" entre o Python e o banco
# pool_pre_ping=True: testa a conexão antes de usar. Se o banco na nuvem (Neon)
# fechou uma conexão parada, o SQLAlchemy descarta e abre outra sozinho.
engine = create_engine(DATABASE_URL, pool_pre_ping=True)

# SessionLocal: fábrica de sessões. Cada requisição ganha a sua.
# autocommit=False -> só grava no banco quando chamarmos db.commit()
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

class Base(DeclarativeBase):
    """Classe mãe de todos os models (as tabelas vão herdar dela)."""


def get_db():
    """Abre uma sessão para a rota e garante que ela fecha no final."""
    db = SessionLocal()
    try:
        yield db  # entrega a sessão para a rota usar
    finally:
        db.close()  # roda sempre, mesmo se a rota der erro
