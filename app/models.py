"""Models: cada classe vira uma tabela no PostgreSQL.

Estilo do SQLAlchemy 2.0:
    estoque: Mapped[int] = mapped_column(Integer)
    Mapped[int]           -> no Python, estoque é um int (o VS Code entende)
    Mapped[Optional[str]] -> a coluna pode ficar vazia (NULL)
    Mapped[str]           -> a coluna é obrigatória (NOT NULL)
"""
from datetime import datetime
from decimal import Decimal
from typing import List, Optional

from sqlalchemy import DateTime, ForeignKey, Integer, Numeric, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class Categoria(Base):
    __tablename__ = "categorias"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    nome: Mapped[str] = mapped_column(String(50), unique=True)
    descricao: Mapped[Optional[str]] = mapped_column(String(200))

    # 1:N -> uma categoria tem vários produtos (por isso List)
    produtos: Mapped[List["Produto"]] = relationship(back_populates="categoria")


class Produto(Base):
    __tablename__ = "produtos"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    nome: Mapped[str] = mapped_column(String(100))
    descricao: Mapped[Optional[str]] = mapped_column(String(300))
    tamanho: Mapped[str] = mapped_column(String(5))  # P, M, G, GG...
    # Numeric(10, 2): número exato com 2 casas. Dinheiro não usa float!
    preco: Mapped[Decimal] = mapped_column(Numeric(10, 2))
    estoque: Mapped[int] = mapped_column(Integer, default=0)

    # Chave estrangeira: o lado "N" do 1:N guarda o id do lado "1"
    categoria_id: Mapped[int] = mapped_column(ForeignKey("categorias.id"))

    categoria: Mapped["Categoria"] = relationship(back_populates="produtos")
    itens: Mapped[List["ItemPedido"]] = relationship(back_populates="produto")


class Cliente(Base):
    __tablename__ = "clientes"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    nome: Mapped[str] = mapped_column(String(100))
    email: Mapped[str] = mapped_column(String(100), unique=True)
    telefone: Mapped[Optional[str]] = mapped_column(String(20))

    # 1:1 -> Optional["Endereco"] (sem List) devolve UM endereço, não uma lista
    # cascade: apagou o cliente, apaga o endereço junto
    endereco: Mapped[Optional["Endereco"]] = relationship(
        back_populates="cliente",
        cascade="all, delete-orphan",
    )
    # 1:N -> um cliente tem vários pedidos (sem cascade: histórico de vendas não some)
    pedidos: Mapped[List["Pedido"]] = relationship(back_populates="cliente")


class Endereco(Base):
    __tablename__ = "enderecos"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    rua: Mapped[str] = mapped_column(String(150))
    numero: Mapped[str] = mapped_column(String(10))
    bairro: Mapped[str] = mapped_column(String(80))
    cidade: Mapped[str] = mapped_column(String(80))
    estado: Mapped[str] = mapped_column(String(2))
    cep: Mapped[str] = mapped_column(String(9))

    # unique=True garante o 1:1 no próprio banco: um cliente, um endereço
    cliente_id: Mapped[int] = mapped_column(ForeignKey("clientes.id"), unique=True)

    cliente: Mapped["Cliente"] = relationship(back_populates="endereco")


class Pedido(Base):
    __tablename__ = "pedidos"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    data: Mapped[datetime] = mapped_column(DateTime, default=datetime.now)
    status: Mapped[str] = mapped_column(String(20), default="criado")  # "criado" ou "cancelado"

    cliente_id: Mapped[int] = mapped_column(ForeignKey("clientes.id"))

    cliente: Mapped["Cliente"] = relationship(back_populates="pedidos")
    # Os itens só existem dentro do pedido: apagou o pedido, apaga os itens
    itens: Mapped[List["ItemPedido"]] = relationship(
        back_populates="pedido", cascade="all, delete-orphan"
    )

    @property
    def total(self) -> Decimal:
        """Calculado na hora, não é coluna no banco."""
        return sum((item.subtotal for item in self.itens), Decimal("0"))


class ItemPedido(Base):
    """Tabela intermediária do N:N entre Pedido e Produto."""

    __tablename__ = "itens_pedido"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    pedido_id: Mapped[int] = mapped_column(ForeignKey("pedidos.id"))
    produto_id: Mapped[int] = mapped_column(ForeignKey("produtos.id"))
    quantidade: Mapped[int] = mapped_column(Integer)
    # Preço copiado no momento da compra: se o produto mudar de preço depois,
    # o pedido antigo continua com o valor que o cliente pagou
    preco_unitario: Mapped[Decimal] = mapped_column(Numeric(10, 2))

    pedido: Mapped["Pedido"] = relationship(back_populates="itens")
    produto: Mapped["Produto"] = relationship(back_populates="itens")

    @property
    def subtotal(self) -> Decimal:
        return self.preco_unitario * self.quantidade


class Usuario(Base):
    """Administrador que faz login (usado na etapa de autenticação)."""

    __tablename__ = "usuarios"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    username: Mapped[str] = mapped_column(String(50), unique=True)
    senha_hash: Mapped[str] = mapped_column(String(200))  # nunca a senha pura
