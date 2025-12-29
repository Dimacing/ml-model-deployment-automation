# Настройка Yandex Cloud

Чек-лист подготовки ресурсов Yandex Cloud для Terraform и деплоя.

## 1) Установка CLI и авторизация

```bash
curl -sSL https://storage.yandexcloud.net/yandexcloud-yc/install.sh | bash
exec -l $SHELL
yc init
```

## 2) Service Account и роли

```bash
yc iam service-account create --name mlops-sa
SA_ID=$(yc iam service-account get --name mlops-sa --format json | jq -r .id)
FOLDER_ID=$(yc config get folder-id)
yc resource-manager folder add-access-binding $FOLDER_ID --role editor --subject serviceAccount:$SA_ID
yc resource-manager folder add-access-binding $FOLDER_ID --role container-registry.images.pusher --subject serviceAccount:$SA_ID
yc resource-manager folder add-access-binding $FOLDER_ID --role storage.admin --subject serviceAccount:$SA_ID
yc resource-manager folder add-access-binding $FOLDER_ID --role monitoring.editor --subject serviceAccount:$SA_ID
yc resource-manager folder add-access-binding $FOLDER_ID --role logging.admin --subject serviceAccount:$SA_ID
```

## 3) Ключ сервисного аккаунта для Terraform

Создайте JSON-ключ и сохраните его на локальной машине:

```bash
yc iam key create --service-account-id $SA_ID --output sa-key.json
```

Путь к файлу укажите в `infrastructure/environments/staging/terraform.tfvars` как `service_account_key_file`.

## 4) Статические ключи для Object Storage

Создайте статические ключи доступа для S3:

```bash
yc iam access-key create --service-account-id $SA_ID
```

Сохраните `access_key_id` и `secret` и укажите их в `terraform.tfvars` как
`storage_access_key` и `storage_secret_key`.

## 5) Object Storage bucket (state + DVC)

```bash
yc storage bucket create --name credit-scoring-mlops --max-size 10737418240
```

## 6) Container Registry

```bash
yc container registry create --name credit-scoring-registry
```

## 7) Сборка и пуш образов

Команды ниже выполняйте из каталога `HW2`.

```bash
REGISTRY_ID=$(yc container registry get --name credit-scoring-registry --format json | jq -r .id)
YC_TOKEN=$(yc iam create-token)
docker login -u oauth -p $YC_TOKEN cr.yandex
docker build -t cr.yandex/$REGISTRY_ID/credit-scoring-backend:latest -f backend/Dockerfile .
docker build -t cr.yandex/$REGISTRY_ID/credit-scoring-frontend:latest -f frontend/Dockerfile frontend
docker push cr.yandex/$REGISTRY_ID/credit-scoring-backend:latest
docker push cr.yandex/$REGISTRY_ID/credit-scoring-frontend:latest
```

## 8) Backend для Terraform state

Отредактируйте `infrastructure/environments/<env>/backend.tf` и укажите bucket и ключи доступа.

## 9) Доступ к Kubernetes

После создания кластера Terraform:

```bash
yc managed-kubernetes cluster get-credentials --name credit-scoring-staging --external
kubectl get nodes
```