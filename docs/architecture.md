# Архитектура

Решение реализует полный MLOps-пайплайн для кредитного скоринга:
подготовка данных, обучение, экспорт в ONNX, оптимизация, CI/CD и мониторинг
на базе Yandex Cloud.

## Основные компоненты

- Данные и артефакты в Object Storage (S3-совместимый)
- CI/CD в GitHub Actions
- Managed Kubernetes для инференса и мониторинга
- Prometheus + Grafana + Loki для observability
- Airflow для автоматизации переобучения
- Evidently для мониторинга дрифта

## Поток

```mermaid
graph TD
  A[Сырые данные] --> B[Подготовка признаков]
  B --> C[Обучение NN]
  C --> D[Экспорт ONNX]
  D --> E[Квантизация]
  E --> F[Хранилище моделей / Object Storage]
  F --> G[Docker сборка с DVC]
  G --> H[Kubernetes деплой]
  H --> I[Inference API]
  I --> J[Prometheus / Grafana]
  I --> K[Логи -> Loki]
  I --> L[Проверки дрифта Evidently]
  L --> M[Переобучение в Airflow]
  M --> C
```

## Сеть и безопасность

- Приватные подсети для узлов и сервисов
- Security Groups с минимально необходимым доступом
- Ingress-контроллер с TLS
- Отдельные node groups для CPU и GPU