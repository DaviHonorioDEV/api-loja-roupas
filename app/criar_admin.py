"""Cria o usuário administrador no banco.

Rodar uma vez, com o venv ativo:  python -m app.criar_admin
"""
from getpass import getpass

from app import models
from app.database import SessionLocal, engine
from app.seguranca import gerar_hash

models.Base.metadata.create_all(bind=engine)

username = input("Usuário: ").strip()
senha = getpass("Senha (não aparece enquanto digita): ")

db = SessionLocal()
if db.query(models.Usuario).filter(models.Usuario.username == username).first():
    print("Esse usuário já existe.")
elif len(senha) < 6:
    print("A senha precisa ter pelo menos 6 caracteres.")
else:
    db.add(models.Usuario(username=username, senha_hash=gerar_hash(senha)))
    db.commit()
    print(f"Administrador '{username}' criado.")
db.close()
