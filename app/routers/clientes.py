"""Rotas de clientes: CRUD completo, com o endereço (1:1) junto."""
from typing import List

from fastapi import APIRouter, Depends, HTTPException, Response
from sqlalchemy.orm import Session, joinedload

from app.database import get_db
from app.models import Cliente, Endereco
from app.routers.comum import atualizar_campos, buscar_ou_404
from app.schemas import ClienteCreate, ClienteOut, ClienteUpdate
from app.seguranca import usuario_atual

router = APIRouter(prefix="/clientes", tags=["Clientes"])


def checar_email_livre(db: Session, email: str, id_atual: int = 0):
    existe = db.query(Cliente).filter(Cliente.email == email, Cliente.id != id_atual).first()
    if existe:
        raise HTTPException(status_code=409, detail="Já existe um cliente com esse e-mail")


def salvar_endereco(cliente: Cliente, dados_endereco: dict):
    """Cria o endereço se o cliente não tem, ou atualiza o que já existe."""
    if cliente.endereco is None:
        cliente.endereco = Endereco(**dados_endereco)
    else:
        atualizar_campos(cliente.endereco, dados_endereco)


@router.get("", response_model=List[ClienteOut])
def listar(db: Session = Depends(get_db)):
    # joinedload: clientes e endereços numa consulta só
    return db.query(Cliente).options(joinedload(Cliente.endereco)).order_by(Cliente.id).all()


@router.get("/{id}", response_model=ClienteOut)
def buscar(id: int, db: Session = Depends(get_db)):
    return buscar_ou_404(db, Cliente, id, "Cliente não encontrado")


@router.post("", response_model=ClienteOut, status_code=201, dependencies=[Depends(usuario_atual)])
def criar(dados: ClienteCreate, db: Session = Depends(get_db)):
    checar_email_livre(db, dados.email)
    # exclude: o endereço é outra tabela, então sai do dicionário do cliente
    cliente = Cliente(**dados.model_dump(exclude={"endereco"}))
    cliente.endereco = Endereco(**dados.endereco.model_dump())
    db.add(cliente)  # salva o endereço junto, por causa do cascade
    db.commit()
    db.refresh(cliente)
    return cliente


@router.put("/{id}", response_model=ClienteOut, dependencies=[Depends(usuario_atual)])
def substituir(id: int, dados: ClienteCreate, db: Session = Depends(get_db)):
    cliente = buscar_ou_404(db, Cliente, id, "Cliente não encontrado")
    checar_email_livre(db, dados.email, id)
    atualizar_campos(cliente, dados.model_dump(exclude={"endereco"}))
    salvar_endereco(cliente, dados.endereco.model_dump())
    db.commit()
    db.refresh(cliente)
    return cliente


@router.patch("/{id}", response_model=ClienteOut, dependencies=[Depends(usuario_atual)])
def alterar(id: int, dados: ClienteUpdate, db: Session = Depends(get_db)):
    cliente = buscar_ou_404(db, Cliente, id, "Cliente não encontrado")
    novos = dados.model_dump(exclude_unset=True)
    if "email" in novos:
        checar_email_livre(db, novos["email"], id)
    novo_endereco = novos.pop("endereco", None)  # tira o endereço do dicionário
    atualizar_campos(cliente, novos)
    if novo_endereco:
        salvar_endereco(cliente, novo_endereco)
    db.commit()
    db.refresh(cliente)
    return cliente


@router.delete("/{id}", status_code=204, dependencies=[Depends(usuario_atual)])
def apagar(id: int, db: Session = Depends(get_db)):
    cliente = buscar_ou_404(db, Cliente, id, "Cliente não encontrado")
    if cliente.pedidos:
        raise HTTPException(status_code=409, detail="Cliente tem pedidos: não pode ser apagado")
    db.delete(cliente)  # apaga o endereço junto (cascade)
    db.commit()
    return Response(status_code=204)
