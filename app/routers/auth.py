"""Login do administrador."""
from fastapi import APIRouter, Depends, HTTPException
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Usuario
from app.seguranca import criar_token, senha_confere, usuario_atual

router = APIRouter(prefix="/auth", tags=["Login"])


@router.post("/login")
def login(form: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    """Recebe usuário e senha. Se estiverem certos, devolve o token."""
    usuario = db.query(Usuario).filter(Usuario.username == form.username).first()
    # Mesma mensagem nos dois casos: não conta para um invasor se o usuário existe
    if usuario is None or not senha_confere(form.password, usuario.senha_hash):
        raise HTTPException(status_code=401, detail="Usuário ou senha incorretos")
    return {"access_token": criar_token(usuario.username), "token_type": "bearer"}


@router.get("/eu")
def eu(usuario: Usuario = Depends(usuario_atual)):
    """Rota de teste: mostra quem está logado."""
    return {"id": usuario.id, "username": usuario.username}
