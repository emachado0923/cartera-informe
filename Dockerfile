FROM python:3.12-slim

# Evita archivos .pyc y hace el log de salida sin buffer
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

WORKDIR /app

# Instala dependencias primero (aprovecha cache de capas de Docker)
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copia el código de la app
COPY main.py .

# Variables de entorno con valores por defecto (se pueden sobreescribir en runtime)
ENV DB_USER=minotauro \
    DB_PASSWORD=.Sapiencia2019# \
    DB_HOST=104.198.246.56 \
    DB_PORT=1521 \
    DB_SID=sid

EXPOSE 8000

CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
