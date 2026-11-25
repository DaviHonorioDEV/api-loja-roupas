"""Rotas de produtos: CRUD completo + filtros por query parameters."""
from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException, Response
from sqlalchemy.orm import Session, joinedload

from app.database import get_db
from app.models import Categoria, Produto
from app.routers.comum import atualizar_campos, buscar_ou_404
from app.schemas import ProdutoCreate, ProdutoOut, ProdutoUpdate
from app.seguranca import usuario_atual

router = APIRouter(prefix="/produtos", tags=["Produtos"])


def padronizar(dados: dict) -> dict:
    """Salva o tamanho sempre em maiúsculo (m -> M), para o filtro ?tamanho= achar."""
    if dados.get("tamanho"):
        dados["tamanho"] = dados["tamanho"].upper()
    return dados


@router.get("", response_model=List[ProdutoOut])
def listar(
    # Parâmetros que NÃO estão no caminho viram query parameters:
    # /produtos?categoria_id=1&preco_min=50&preco_max=100&tamanho=M
    categoria_id: Optional[int] = None,
    preco_min: Optional[float] = None,
    preco_max: Optional[float] = None,
    tamanho: Optional[str] = None,
    db: Session = Depends(get_db),
):
    # joinedload: busca produtos E categorias numa consulta só (evita o N+1)
    consulta = db.query(Produto).options(joinedload(Produto.categoria))

    # Cada filtro só entra se foi enviado
    if categoria_id is not None:
        consulta = consulta.filter(Produto.categoria_id == categoria_id)
    if preco_min is not None:
        consulta = consulta.filter(Produto.preco >= preco_min)
    if preco_max is not None:
        consulta = consulta.filter(Produto.preco <= preco_max)
    if tamanho is not None:
        consulta = consulta.filter(Produto.tamanho == tamanho.upper())

    return consulta.order_by(Produto.id).all()


@router.get("/{id}", response_model=ProdutoOut)
def buscar(id: int, db: Session = Depends(get_db)):
    return buscar_ou_404(db, Produto, id, "Produto não encontrado")


@router.post("", response_model=ProdutoOut, status_code=201, dependencies=[Depends(usuario_atual)])
def criar(dados: ProdutoCreate, db: Session = Depends(get_db)):
    buscar_ou_404(db, Categoria, dados.categoria_id, "Categoria não encontrada")  # a categoria precisa existir
    produto = Produto(**padronizar(dados.model_dump()))
    db.add(produto)
    db.commit()
    db.refresh(produto)
    return produto


@router.put("/{id}", response_model=ProdutoOut, dependencies=[Depends(usuario_atual)])
def substituir(id: int, dados: ProdutoCreate, db: Session = Depends(get_db)):
    produto = buscar_ou_404(db, Produto, id, "Produto não encontrado")
    buscar_ou_404(db, Categoria, dados.categoria_id, "Categoria não encontrada")
    atualizar_campos(produto, padronizar(dados.model_dump()))
    db.commit()
    db.refresh(produto)
    return produto


@router.patch("/{id}", response_model=ProdutoOut, dependencies=[Depends(usuario_atual)])
def alterar(id: int, dados: ProdutoUpdate, db: Session = Depends(get_db)):
    produto = buscar_ou_404(db, Produto, id, "Produto não encontrado")
    novos = padronizar(dados.model_dump(exclude_unset=True))
    if "categoria_id" in novos:
        buscar_ou_404(db, Categoria, novos["categoria_id"], "Categoria não encontrada")
    atualizar_campos(produto, novos)
    db.commit()
    db.refresh(produto)
    return produto


@router.delete("/{id}", status_code=204, dependencies=[Depends(usuario_atual)])
def apagar(id: int, db: Session = Depends(get_db)):
    produto = buscar_ou_404(db, Produto, id, "Produto não encontrado")
    if produto.itens:
        raise HTTPException(status_code=409, detail="Produto já foi vendido: não pode ser apagado")
    db.delete(produto)
    db.commit()
    return Response(status_code=204)
