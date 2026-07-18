FROM python:3.11-slim

ENV PYTHONUNBUFFERED=1

RUN apt-get update && \
    apt-get install -y --no-install-recommends ffmpeg git build-essential && \
    rm -rf /var/lib/apt/lists/*

WORKDIR /app

# Copia requirements e instala pip
COPY backend/requirements.txt /app/requirements.txt
RUN pip install --upgrade pip

# Instala PyTorch CPU wheel (ajuste se quiser outra versão)
RUN pip install torch --index-url https://download.pytorch.org/whl/cpu

# Instala o restante das dependências
RUN pip install -r /app/requirements.txt

COPY . /app

# Porta (ajuste se Render espera outra)
CMD ["uvicorn", "backend.main:app", "--host", "0.0.0.0", "--port", "10000"]
