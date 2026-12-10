# Imagem base: Python 3.11 enxuto (mesma versão usada no Render)
FROM python:3.11-slim

# Não gera arquivos .pyc e mostra os logs na hora
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

WORKDIR /app

# Instala as dependências primeiro: se só o código mudar,
# o Docker reaproveita essa camada e o build fica mais rápido
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copia o código da API
COPY app ./app

EXPOSE 8000

# DATABASE_URL e SECRET_KEY vêm de variáveis de ambiente (nunca ficam na imagem)
CMD ["sh", "-c", "uvicorn app.main:app --host 0.0.0.0 --port ${PORT:-8000}"]
