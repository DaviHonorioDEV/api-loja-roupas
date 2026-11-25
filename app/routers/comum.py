"""Funções usadas por todos os routers."""
from fastapi import HTTPException
from sqlalchemy.orm import Session


def buscar_ou_404(db: Session, model, id: int, mensagem: str):
    """Busca um registro pelo id. Se não existir, responde 404."""
    objeto = db.get(model, id)
    if objeto is None:
        raise HTTPException(status_code=404, detail=mensagem)
    return objeto


def atualizar_campos(objeto, dados: dict):
    """Copia cada campo do dicionário para o objeto (usado no PUT e no PATCH)."""
    for campo, valor in dados.items():
        setattr(objeto, campo, valor)  # igual a: objeto.campo = valor
