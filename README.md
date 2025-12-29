# HW2 - Промышленный MLOps для кредитного скоринга (Yandex Cloud)

Этот каталог содержит полный итоговый проект по дисциплине
"Автоматизация процессов доставки и развертывания моделей машинного обучения".
Проект автономный: данные и артефакты хранятся в `data` и `models`.
Важно: все команды ниже выполняйте из каталога `HW2`.

## Содержание

- `docs/architecture.md` - архитектура и поток данных/модели
- `docs/yandex-cloud-setup.md` - чек-лист настройки Yandex Cloud
- `scripts/` - подготовка данных, обучение, ONNX, валидация, оптимизация, бенчмарки, дрифт
- `backend/` - сервис инференса FastAPI (ONNX)
- `frontend/` - статический UI через Nginx
- `deployment/kubernetes/` - манифесты K8s (Deployments, Services, Ingress, ConfigMaps, Secrets)
- `infrastructure/` - Terraform-модули и окружения для Yandex Cloud
- `monitoring/` - Prometheus, Grafana дашборды, Loki, алерты, runbook
- `airflow/` - DAG для автоматического переобучения
- `reports/` - отчеты бенчмарков и дрифта (пример + генерация)

## Требования

Локальные инструменты:
- Python 3.10+
- Docker
- kubectl + Helm 3
- Terraform 1.6+
- Yandex Cloud CLI (`yc`)

Ресурсы Yandex Cloud:
- Cloud и Folder
- Object Storage bucket (для Terraform state и DVC)
- Managed Kubernetes cluster
- Container Registry

См. `docs/yandex-cloud-setup.md`.

## Локальная настройка

```bash
python -m venv .venv
. .venv/bin/activate  # на Windows: .venv/Scripts/activate
pip install -r requirements-ml.txt
```

## Этап 0. Подготовка данных

Скрипт `scripts/data/prepare_dataset.py` скачивает датасет UCI,
очищает столбцы и формирует train/test в `data/processed`.
Если данные уже подготовлены, этот шаг можно пропустить.

```bash
python -m scripts.data.prepare_dataset --raw-dir data/raw --processed-dir data/processed
```

Если загрузка из интернета недоступна, скачайте файл вручную и передайте путь
через `--input`. Поддерживаемые форматы: `.csv`, `.zip`, `.xls`.

Пример:

```bash
python -m scripts.data.prepare_dataset --input /path/to/UCI_Credit_Card.csv.zip --processed-dir data/processed
```

## Этап 1. Подготовка модели

Обучите NN, экспортируйте в ONNX, проверьте корректность и оптимизируйте.

```bash
python -m scripts.model_training.train_nn --train-path data/processed/train.csv --test-path data/processed/test.csv --out-dir models
python -m scripts.model_training.export_onnx --model-path models/model.pt --scaler-path models/scaler.pkl --out-path models/model.onnx
python -m scripts.model_training.validate_onnx --model-path models/model.pt --onnx-path models/model.onnx --scaler-path models/scaler.pkl --test-path data/processed/test.csv
python -m scripts.model_training.optimize_model --model-path models/model.pt --scaler-path models/scaler.pkl --test-path data/processed/test.csv --out-dir models
```

### Бенчмарки

```bash
python -m scripts.benchmarks.benchmark_inference --model-path models/model.pt --onnx-path models/model.onnx --quantized-path models/model_quantized.pt --test-path data/processed/test.csv --out-path reports/benchmarks/benchmark_results.json
```

Нагрузочное тестирование (API должен быть запущен):

```bash
pip install locust
locust -f scripts/benchmarks/locustfile.py --headless -u 50 -r 5 -t 2m --host http://localhost:8000
```

Шаблон отчета: `reports/benchmarks/benchmark_report.md`.

## Этап 2. IaC для Yandex Cloud

Terraform-структура в `infrastructure` с модулями:
- network
- kubernetes
- storage
- monitoring

Инициализация backend (remote state):

```bash
cd infrastructure/environments/staging
cp terraform.tfvars.example terraform.tfvars
terraform init
terraform plan
terraform apply
```

В `terraform.tfvars` укажите `service_account_key_file` (JSON-ключ сервисного аккаунта),
а также `storage_access_key` и `storage_secret_key` для Object Storage.

См. `docs/yandex-cloud-setup.md` и `infrastructure/README.md`.

## Этап 3. Контейнеризация и Kubernetes

Локальный запуск API:

```bash
pip install -r backend/requirements.txt
uvicorn backend.app.main:app --host 0.0.0.0 --port 8000
```

Backend образ (multi-stage + DVC):

```bash
docker build -t credit-scoring-backend:local -f backend/Dockerfile .
```

### DVC (опционально, но рекомендуется)

Инициализируйте DVC и отправьте артефакты в Object Storage,
чтобы Docker-сборка могла подтянуть их на DVC-стадии.

```bash
dvc init
dvc remote add -d yc s3://credit-scoring-mlops/dvc
dvc remote modify yc endpointurl https://storage.yandexcloud.net
dvc remote modify yc access_key_id YOUR_ACCESS_KEY
dvc remote modify yc secret_access_key YOUR_SECRET_KEY
dvc add models
dvc add data
dvc push
```

Для DVC pull в сборке передайте аргументы:

```bash
docker build --build-arg DVC_REMOTE_URL=s3://credit-scoring-mlops/dvc --build-arg DVC_ACCESS_KEY_ID=YOUR_ACCESS_KEY --build-arg DVC_SECRET_ACCESS_KEY=YOUR_SECRET_KEY -t credit-scoring-backend:local -f backend/Dockerfile .
```

Frontend образ:

```bash
docker build -t credit-scoring-frontend:local -f frontend/Dockerfile frontend
```

Деплой в Kubernetes:

```bash
kubectl apply -f deployment/kubernetes
kubectl rollout status deployment/credit-scoring-api
```

Опциональные ресурсы (drift CronJob, canary):

```bash
kubectl apply -f deployment/kubernetes/optional
```

## Этап 4. CI/CD

Workflow-файлы находятся в `.github/workflows`.
Для включения в GitHub Actions скопируйте их в `.github/workflows/` в корне репозитория.

Этапы: build -> test -> scan -> deploy -> monitor.
Включены Trivy (уязвимости) и Bandit (статический анализ).

## Этап 5. Мониторинг и observability

Установка kube-prometheus-stack:

```bash
helm repo add prometheus-community https://prometheus-community.github.io/helm-charts
helm repo update
helm upgrade --install monitoring prometheus-community/kube-prometheus-stack -f monitoring/prometheus/values.yaml
```

Установка Loki:

```bash
helm repo add grafana https://grafana.github.io/helm-charts
helm repo update
helm upgrade --install loki grafana/loki-stack -f monitoring/loki/values.yaml
```

Импортируйте дашборды из `monitoring/grafana/dashboards`.
Правила алертов: `monitoring/alerts/alert_rules.yaml`.
Runbook: `monitoring/runbook.md`.

Применить алерты:

```bash
kubectl apply -f monitoring/alerts/alert_rules.yaml
```

## Этап 6. Мониторинг дрифта

Evidently скрипт:

```bash
python -m scripts.monitoring.compute_drift --reference data/processed/train.csv --current data/processed/test.csv --out-dir reports/drift
```

Шаблон CronJob: `deployment/kubernetes/optional/drift-cronjob.yaml`.

## Этап 7. Пайплайн переобучения

Airflow DAG: `airflow/dags/retraining_dag.py`.
Запускает цепочку: drift check -> retrain -> validate -> canary deploy.

## Опциональные улучшения

- Istio для blue-green или продвинутого канареечного роутинга.
- Seldon Core для управления жизненным циклом моделей и A/B тестов.
- Redis cache для фич и снижения латентности.

## Примечания

- GPU-бенчмарки опциональны. Скрипты пропускают CUDA при ее отсутствии.
- Замените registry и cluster значения в Kubernetes манифестах.
- Обновите секреты для S3-совместимого Object Storage (Yandex Cloud).