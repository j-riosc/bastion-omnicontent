FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
PYTHONUNBUFFERED=1 \
PIP_NO_CACHE_DIR=1

RUN groupadd --gid 10001 bastiongroup && \
useradd --uid 10001 --gid bastiongroup --shell /usr/sbin/nologin --create-home bastionuser

WORKDIR /app

COPY requirements.txt .
RUN pip install --upgrade pip && \
pip install -r requirements.txt

COPY --chown=bastionuser:bastiongroup app/ ./app/

USER bastionuser

ENV PORT=8080
EXPOSE 8080

CMD ["sh", "-c", "uvicorn app.main:app --host 0.0.0.0 --port ${PORT:-8080}"]
