# 👕 API Loja de Roupas

API REST para gerenciar uma loja de roupas online: catálogo de produtos, clientes, pedidos com controle de estoque e área administrativa protegida por login.

🔗 **API no ar:** [api-loja-roupas-di5g.onrender.com/docs](https://api-loja-roupas-di5g.onrender.com/docs) (hospedada no Render, com banco PostgreSQL no Neon). No plano grátis, o primeiro acesso pode levar cerca de 1 minuto.

![Python](https://img.shields.io/badge/Python-3.9+-3776AB?logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-009688?logo=fastapi&logoColor=white)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-4169E1?logo=postgresql&logoColor=white)
![SQLAlchemy](https://img.shields.io/badge/SQLAlchemy_2.0-D71F00?logo=sqlalchemy&logoColor=white)
[![Testes](https://github.com/DaviHonorioDEV/api-loja-roupas/actions/workflows/testes.yml/badge.svg)](https://github.com/DaviHonorioDEV/api-loja-roupas/actions/workflows/testes.yml)
![Docker](https://img.shields.io/badge/Docker-2496ED?logo=docker&logoColor=white)

---

## ✨ Funcionalidades

- **CRUD completo** de categorias, produtos e clientes (com endereço)
- **Filtros** na listagem de produtos: por categoria, faixa de preço e tamanho
- **Pedidos com vários itens**, baixa automática de estoque e total calculado
- **Transação "tudo ou nada"**: se um item do pedido falha, nada é salvo
- **Preço congelado**: o pedido guarda o preço do momento da compra
- **Cancelamento** de pedido com devolução ao estoque (pedidos nunca são apagados)
- **Login com JWT**: leitura é pública; criar, editar e apagar exigem administrador
- **Senhas com hash bcrypt** (nunca salvas em texto puro)
- **19 testes automáticos** com pytest, usando um banco de teste separado
- **Documentação interativa** gerada automaticamente em `/docs` (Swagger)

## 🛠️ Tecnologias

| Tecnologia | Uso no projeto |
|---|---|
| **FastAPI** | framework da API, validação e documentação automática |
| **PostgreSQL** | banco de dados |
| **SQLAlchemy 2.0** | ORM: tabelas como classes Python (`Mapped`, `relationship`) |
| **Pydantic** | schemas de entrada e saída, com validação dos dados |
| **PyJWT + bcrypt** | tokens de login e hash de senhas |
| **pytest** | testes automáticos |
| **Docker** | roda a API + PostgreSQL com um comando |
| **GitHub Actions** | roda os testes e monta a imagem Docker a cada push |

## 🗂️ Modelo de dados

```mermaid
erDiagram
    CATEGORIA ||--o{ PRODUTO : "tem"
    CLIENTE ||--o| ENDERECO : "mora em"
    CLIENTE ||--o{ PEDIDO : "faz"
    PEDIDO ||--|{ ITEM_PEDIDO : "contém"
    PRODUTO ||--o{ ITEM_PEDIDO : "aparece em"

    CATEGORIA {
        int id PK
        string nome
    }
    PRODUTO {
        int id PK
        string nome
        string tamanho
        decimal preco
        int estoque
        int categoria_id FK
    }
    CLIENTE {
        int id PK
        string nome
        string email
    }
    ENDERECO {
        int id PK
        string rua
        string cidade
        int cliente_id FK
    }
    PEDIDO {
        int id PK
        datetime data
        string status
        int cliente_id FK
    }
    ITEM_PEDIDO {
        int id PK
        int pedido_id FK
        int produto_id FK
        int quantidade
        decimal preco_unitario
    }
```

Os três tipos de relacionamento aparecem no projeto:

- **1:1**: cliente ↔ endereço
- **1:N**: categoria → produtos e cliente → pedidos
- **N:N**: pedidos ↔ produtos, pela tabela intermediária `itens_pedido`

## 🧠 Decisões técnicas

- **Dinheiro com `Numeric(10, 2)`** em vez de `float`, para não haver erro de centavos.
- **Transação no pedido**: as alterações de estoque só são gravadas no `commit()` final. Se qualquer item falhar (produto inexistente ou sem estoque), o pedido inteiro é descartado.
- **Preço copiado para o item do pedido** (`preco_unitario`): mudar o preço de um produto não altera pedidos antigos.
- **Total como `@property`**: calculado na hora a partir dos itens, então nunca fica desatualizado.
- **Pedidos são cancelados, não apagados**: o histórico de vendas é preservado. Clientes com pedidos também não podem ser apagados.
- **Mensagem de login genérica** ("Usuário ou senha incorretos"), para não revelar quais usuários existem.
- **Segredos no `.env`** (fora do Git): senha do banco e chave que assina os tokens.

## 📁 Estrutura

```
api-loja-roupas/
├── app/
│   ├── main.py          # cria a API e registra as rotas
│   ├── config.py        # lê as configurações do .env
│   ├── database.py      # conexão com o banco e sessão
│   ├── models.py        # tabelas (SQLAlchemy)
│   ├── schemas.py       # formato do JSON de entrada e saída (Pydantic)
│   ├── seguranca.py     # hash de senha, tokens JWT e proteção das rotas
│   ├── criar_admin.py   # script para criar o administrador
│   └── routers/         # rotas: auth, categorias, produtos, clientes, pedidos
├── tests/               # testes automáticos (pytest)
├── .github/workflows/   # GitHub Actions: testes a cada push
├── Dockerfile           # receita da imagem Docker da API
├── docker-compose.yml   # sobe API + PostgreSQL juntos
├── .env.example         # modelo das configurações
└── requirements.txt
```

## 🚀 Como rodar

### Opção 1: com Docker (mais rápido)

**Pré-requisito:** Docker instalado.

```bash
git clone https://github.com/DaviHonorioDEV/api-loja-roupas.git
cd api-loja-roupas
docker compose up --build
```

Pronto: a API e o PostgreSQL sobem juntos. Abra **http://localhost:8000/docs**. Para criar o administrador:

```bash
docker compose exec api python -m app.criar_admin
```

### Opção 2: sem Docker

**Pré-requisitos:** Python 3.9+ e PostgreSQL.

```bash
# 1. Clonar o projeto
git clone https://github.com/DaviHonorioDEV/api-loja-roupas.git
cd api-loja-roupas

# 2. Criar e ativar o ambiente virtual
python3 -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate

# 3. Instalar as dependências
pip install -r requirements.txt

# 4. Criar o banco
createdb loja_roupas

# 5. Configurar o .env (depois edite com o seu usuário e senha do PostgreSQL)
cp .env.example .env
python -c "import secrets; print(secrets.token_hex(32))"   # cole o resultado em SECRET_KEY

# 6. Criar o administrador
python -m app.criar_admin

# 7. Rodar a API
uvicorn app.main:app --reload
```

Abra **http://127.0.0.1:8000/docs** para testar todas as rotas pelo navegador. Para usar as rotas protegidas, clique em **Authorize** e entre com o usuário administrador.

## 🧪 Testes

```bash
pytest
```

Os testes também rodam sozinhos no **GitHub Actions** a cada push (veja o selo no topo). São 19 testes, que rodam num banco SQLite separado (`teste.db`) e não afetam os dados reais. Eles cobrem:

- **Login**: rotas protegidas, senha errada, token falso e senha salva com hash
- **Produtos**: validação (422), nome repetido (409), PATCH parcial e filtros
- **Pedidos**: baixa de estoque, total, estoque insuficiente, transação, preço congelado e cancelamento

## 📌 Rotas

🔒 = exige login de administrador

| Método | Rota | Descrição |
|---|---|---|
| POST | `/auth/login` | faz login e devolve o token |
| GET | `/auth/eu` 🔒 | mostra o usuário logado |
| GET | `/categorias` | lista as categorias |
| GET | `/categorias/{id}` | busca uma categoria |
| POST · PUT · PATCH · DELETE | `/categorias` 🔒 | cria, edita e apaga categorias |
| GET | `/produtos?categoria_id=&preco_min=&preco_max=&tamanho=` | lista produtos com filtros |
| GET | `/produtos/{id}` | busca um produto |
| POST · PUT · PATCH · DELETE | `/produtos` 🔒 | cria, edita e apaga produtos |
| GET | `/clientes` · `/clientes/{id}` | lista e busca clientes (com endereço) |
| POST · PUT · PATCH · DELETE | `/clientes` 🔒 | cria, edita e apaga clientes |
| GET | `/pedidos?cliente_id=&status=` | lista pedidos com filtros |
| GET | `/pedidos/{id}` | busca um pedido com itens e total |
| POST | `/pedidos` 🔒 | cria um pedido e dá baixa no estoque |
| PATCH | `/pedidos/{id}/cancelar` 🔒 | cancela e devolve o estoque |
| GET | `/health` | confere se a API está conectada ao banco |

**Exemplo:** criar um pedido

```json
POST /pedidos
{
  "cliente_id": 1,
  "itens": [
    {"produto_id": 1, "quantidade": 2},
    {"produto_id": 2, "quantidade": 1}
  ]
}
```

Resposta `201`:

```json
{
  "id": 1,
  "data": "2026-11-25T14:30:00",
  "status": "criado",
  "cliente_id": 1,
  "itens": [
    {"produto_id": 1, "quantidade": 2, "preco_unitario": 49.9, "subtotal": 99.8},
    {"produto_id": 2, "quantidade": 1, "preco_unitario": 79.9, "subtotal": 79.9}
  ],
  "total": 179.7
}
```

## 🔜 Próximos passos

- Migrações de banco com Alembic
- Paginação nas listagens

---

Feito por **Davi Ricardo** · [GitHub](https://github.com/DaviHonorioDEV) · [LinkedIn](https://www.linkedin.com/in/davi-ricardo-patr%C3%ADcio-cunha-306165444/)
