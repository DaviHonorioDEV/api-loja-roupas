"""Rotas de categorias: CRUD completo."""
from typing import List

from fastapi import APIRouter, Depends, HTTPException, Response
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Categoria
from app.routers.comum import atualizar_campos, buscar_ou_404
from app.schemas import CategoriaCreate, CategoriaOut, CategoriaUpdate
from app.seguranca import usuario_atual

# prefix: todas as rotas daqui começam com /categorias
# tags: agrupa as rotas no /docs
router = APIRouter(prefix="/categorias", tags=["Categorias"])


def checar_nome_livre(db: Session, nome: str, id_atual: int = 0):
    """O nome da categoria é único: 409 se outra categoria já usa esse nome."""
    existe = db.query(Categoria).filter(Categoria.nome == nome, Categoria.id != id_atual).first()
    if existe:
        raise HTTPException(status_code=409, detail="Já existe uma categoria com esse nome")


@router.get("", response_model=List[CategoriaOut])
def listar(db: Session = Depends(get_db)):
    return db.query(Categoria).order_by(Categoria.id).all()


@router.get("/{id}", response_model=CategoriaOut)
def buscar(id: int, db: Session = Depends(get_db)):
    return buscar_ou_404(db, Categoria, id, "Categoria não encontrada")


@router.post("", response_model=CategoriaOut, status_code=201, dependencies=[Depends(usuario_atual)])
def criar(dados: CategoriaCreate, db: Session = Depends(get_db)):
    checar_nome_livre(db, dados.nome)
    categoria = Categoria(**dados.model_dump())  # ** abre o dicionário: nome=..., descricao=...
    db.add(categoria)
    db.commit()
    db.refresh(categoria)  # recarrega do banco, agora com o id gerado
    return categoria


@router.put("/{id}", response_model=CategoriaOut, dependencies=[Depends(usuario_atual)])
def substituir(id: int, dados: CategoriaCreate, db: Session = Depends(get_db)):
    categoria = buscar_ou_404(db, Categoria, id, "Categoria não encontrada")
    checar_nome_livre(db, dados.nome, id)
    atualizar_campos(categoria, dados.model_dump())  # PUT: troca TODOS os campos
    db.commit()
    db.refresh(categoria)
    return categoria


@router.patch("/{id}", response_model=CategoriaOut, dependencies=[Depends(usuario_atual)])
def alterar(id: int, dados: CategoriaUpdate, db: Session = Depends(get_db)):
    categoria = buscar_ou_404(db, Categoria, id, "Categoria não encontrada")
    novos = dados.model_dump(exclude_unset=True)  # PATCH: só os campos que vieram no JSON
    if "nome" in novos:
        checar_nome_livre(db, novos["nome"], id)
    atualizar_campos(categoria, novos)
    db.commit()
    db.refresh(categoria)
    return categoria


@router.delete("/{id}", status_code=204, dependencies=[Depends(usuario_atual)])
def apagar(id: int, db: Session = Depends(get_db)):
    categoria = buscar_ou_404(db, Categoria, id, "Categoria não encontrada")
    if categoria.produtos:
        raise HTTPException(status_code=409, detail="Categoria tem produtos: mova ou apague os produtos antes")
    db.delete(categoria)
    db.commit()
    return Response(status_code=204)  # 204 = deu certo, sem conteúdo na resposta
