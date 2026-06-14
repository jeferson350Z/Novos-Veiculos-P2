FROM python:3.11-slim

# Metadados
LABEL maintainer="Novos Veículos"
LABEL description="Sistema de concessionária - Novos Veículos"

# Definir diretório de trabalho
WORKDIR /app

# Copiar requirements primeiro (cache de camadas Docker)
COPY requirements.txt .

# Instalar dependências
RUN apt-get update \
    && apt-get install -y --no-install-recommends curl \
    && rm -rf /var/lib/apt/lists/* \
    && pip install --no-cache-dir -r requirements.txt

# Copiar código-fonte (exceto venv e __pycache__)
COPY app.py .
COPY patterns/ ./patterns/
COPY domain/ ./domain/
COPY infra/ ./infra/
COPY controllers/ ./controllers/
COPY services/ ./services/
COPY repositories/ ./repositories/
COPY microsservicos/ ./microsservicos/
COPY templates/ ./templates/
COPY static/ ./static/
COPY tests/ ./tests/

# Expor a porta da aplicação
EXPOSE 5000

# Variáveis de ambiente
ENV FLASK_ENV=production
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

# Comando para iniciar a aplicação
CMD ["sh", "-c", "gunicorn app:app --bind 0.0.0.0:${PORT:-5000} --workers 2"]
