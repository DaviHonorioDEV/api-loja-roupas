"""Rotas de pedidos: criar (com itens e baixa no estoque), listar, buscar e cancelar."""
from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session, joinedload

from app.database import get_db
from app.models import Cliente, ItemPedido, Pedido, Produto
from app.routers.comum import buscar_ou_404
from app.schemas import PedidoCreate, PedidoOut
from app.seguranca import usuario_atual

router = APIRouter(prefix="/pedidos", tags=["Pedidos"])


@router.get("", response_model=List[PedidoOut])
def listar(
    cliente_id: Optional[int] = None,  # /pedidos?cliente_id=1
    status: Optional[str] = None,      # /pedidos?status=cancelado
    db: Session = Depends(get_db),
):
    # joinedload: traz os pedidos e os itens numa consulta só
    consulta = db.query(Pedido).options(joinedload(Pedido.itens))
    if cliente_id is not None:
        consulta = consulta.filter(Pedido.cliente_id == cliente_id)
    if status is not None:
        consulta = consulta.filter(Pedido.status == status)
    return consulta.order_by(Pedido.id).all()


@router.get("/{id}", response_model=PedidoOut)
def buscar(id: int, db: Session = Depends(get_db)):
    return buscar_ou_404(db, Pedido, id, "Pedido não encontrado")


@router.post("", response_model=PedidoOut, status_code=201, dependencies=[Depends(usuario_atual)])
def criar(dados: PedidoCreate, db: Session = Depends(get_db)):
    buscar_ou_404(db, Cliente, dados.cliente_id, "Cliente não encontrado")

    pedido = Pedido(cliente_id=dados.cliente_id)

    for item in dados.itens:
        produto = db.get(Produto, item.produto_id)
        if produto is None:
            raise HTTPException(status_code=404, detail=f"Produto {item.produto_id} não encontrado")
        if produto.estoque < item.quantidade:
            raise HTTPException(
                status_code=409,
                detail=f"Estoque insuficiente para '{produto.nome}': tem {produto.estoque}",
            )

        produto.estoque -= item.quantidade  # dá baixa no estoque

        # Cada item é uma linha da tabela ponte (itens_pedido).
        # O preço é copiado AGORA: se o produto mudar de preço depois, o pedido não muda.
        pedido.itens.append(
            ItemPedido(produto_id=produto.id, quantidade=item.quantidade, preco_unitario=produto.preco)
        )

    # Transação: tudo acima só é gravado aqui, de uma vez.
    # Se algum item der erro (raise), o commit nunca acontece e nada é salvo.
    db.add(pedido)  # os itens vão junto (cascade)
    db.commit()
    db.refresh(pedido)
    return pedido


@router.patch("/{id}/cancelar", response_model=PedidoOut, dependencies=[Depends(usuario_atual)])
def cancelar(id: int, db: Session = Depends(get_db)):
    pedido = buscar_ou_404(db, Pedido, id, "Pedido não encontrado")
    if pedido.status == "cancelado":
        raise HTTPException(status_code=409, detail="Pedido já está cancelado")

    for item in pedido.itens:
        item.produto.estoque += item.quantidade  # devolve ao estoque

    pedido.status = "cancelado"  # não apaga: o pedido fica no histórico
    db.commit()
    db.refresh(pedido)
    return pedido
