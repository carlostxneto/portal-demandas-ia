# Imagem enxuta com Python 3.13
FROM python:3.13-slim

# Não gerar .pyc e mostrar logs na hora
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1

WORKDIR /code

# Instalar dependências primeiro aproveita o cache do Docker quando só o código muda
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY app ./app

# Não rodar como root dentro do container
RUN useradd --create-home appuser
USER appuser

EXPOSE 8000
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
