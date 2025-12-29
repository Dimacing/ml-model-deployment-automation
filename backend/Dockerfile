# Build dependencies
FROM python:3.11-slim AS builder
WORKDIR /app
COPY backend/requirements.txt /app/requirements.txt
RUN pip install --user --no-cache-dir -r /app/requirements.txt

# DVC stage (optional pull from Object Storage)
FROM python:3.11-slim AS dvc
WORKDIR /app
COPY --from=builder /root/.local /root/.local
ENV PATH=/root/.local/bin:$PATH
RUN apt-get update && apt-get install -y git && rm -rf /var/lib/apt/lists/*
RUN pip install --no-cache-dir dvc[s3]
COPY . /app

ARG DVC_REMOTE_URL=""
ARG DVC_ACCESS_KEY_ID=""
ARG DVC_SECRET_ACCESS_KEY=""
ARG DVC_REGION="ru-central1"
ARG DVC_ENDPOINT="https://storage.yandexcloud.net"

RUN if [ -d /app/.dvc ]; then \
      if [ -n "$DVC_REMOTE_URL" ]; then \
        dvc remote add -f yc "$DVC_REMOTE_URL" && \
        dvc remote modify yc access_key_id "$DVC_ACCESS_KEY_ID" && \
        dvc remote modify yc secret_access_key "$DVC_SECRET_ACCESS_KEY" && \
        dvc remote modify yc region "$DVC_REGION" && \
        dvc remote modify yc endpointurl "$DVC_ENDPOINT"; \
      fi; \
      dvc pull -R /app || true; \
    else \
      echo "DVC not configured, skipping pull"; \
    fi

# Runtime
FROM python:3.11-slim
WORKDIR /app
COPY --from=builder /root/.local /root/.local
COPY --from=dvc /app /app
ENV PATH=/root/.local/bin:$PATH
ENV PYTHONPATH=/app
EXPOSE 8000
CMD ["uvicorn", "backend.app.main:app", "--host", "0.0.0.0", "--port", "8000"]
