"""Senhas e tokens: tudo o que o login precisa."""
from datetime import datetime, timedelta, timezone

import bcrypt
import jwt
from fastapi import Depends, HTTPException
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session

from app.config import SECRET_KEY, TOKEN_MINUTOS
from app.database import get_db
from app.models import Usuario

ALGORITMO = "HS256"

# Diz ao FastAPI onde se pega o token. Também cria o botão "Authorize" no /docs.
oauth2 = OAuth2PasswordBearer(tokenUrl="/auth/login")


# ---------- Senhas ----------
def gerar_hash(senha: str) -> str:
    """'minhasenha' -> '$2b$12$...'. Não dá para voltar do hash para a senha."""
    return bcrypt.hashpw(senha.encode(), bcrypt.gensalt()).decode()


def senha_confere(senha: str, senha_hash: str) -> bool:
    """Gera o hash da senha digitada e compara com o que está no banco."""
    return bcrypt.checkpw(senha.encode(), senha_hash.encode())


# ---------- Tokens (JWT) ----------
def criar_token(username: str) -> str:
    """Cria um 'crachá' assinado com o nome do usuário e a hora em que vence."""
    vence = datetime.now(timezone.utc) + timedelta(minutes=TOKEN_MINUTOS)
    dados = {"sub": username, "exp": vence}  # sub = de quem é; exp = quando vence
    return jwt.encode(dados, SECRET_KEY, algorithm=ALGORITMO)


def usuario_atual(token: str = Depends(oauth2), db: Session = Depends(get_db)) -> Usuario:
    """Dependência que protege uma rota: sem token válido, responde 401."""
    erro = HTTPException(
        status_code=401,
        detail="Faça login para usar esta rota",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        dados = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITMO])  # confere assinatura e validade
    except jwt.PyJWTError:  # token falso, alterado ou vencido
        raise erro
    usuario = db.query(Usuario).filter(Usuario.username == dados.get("sub")).first()
    if usuario is None:
        raise erro
    return usuario
