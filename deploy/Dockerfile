# adjudica.cl / HABITA+ — imagen para el VPS (adjudica.basti.cl). Se construye desde la raíz del repo:
#   docker compose -f deploy/docker-compose.yml build
FROM node:20-alpine AS web
WORKDIR /web
COPY web/package.json web/package-lock.json* ./
RUN npm ci --no-audit --no-fund || npm install --no-audit --no-fund
COPY web/ ./
RUN npm run build

FROM python:3.12-slim
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 TZ=America/Santiago
WORKDIR /app
COPY requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt
COPY server.py ./
COPY motor/ motor/
COPY territorio/ territorio/
COPY datos_demo/ datos_demo/
COPY --from=web /web/dist web/dist
RUN useradd -r -u 10001 adjudica && mkdir -p datos_locales && chown adjudica datos_locales
USER adjudica
EXPOSE 8000
# server.py por sí solo escucha en 127.0.0.1; en el contenedor tiene que escuchar en todas las interfaces.
CMD ["python", "-m", "uvicorn", "server:app", "--host", "0.0.0.0", "--port", "8000", "--log-level", "warning"]
