# Terraform инфраструктура

Модули:
- `network` - VPC, подсети, security groups
- `kubernetes` - Managed K8s и node groups (CPU/GPU)
- `storage` - Object Storage bucket
- `monitoring` - logging group

Окружения:
- `environments/staging`
- `environments/production`

## Использование

1. Отредактируйте `backend.tf` (bucket и ключи доступа).
2. Скопируйте `terraform.tfvars.example` в `terraform.tfvars` и заполните значения.
3. Укажите путь до JSON-ключа сервисного аккаунта в `service_account_key_file`.
4. Укажите `storage_access_key` и `storage_secret_key` для Object Storage.
5. Выполните:

```bash
terraform init
terraform plan
terraform apply
```

## Примечания

- GPU node group включается переменной `enable_gpu`.
- Security groups разрешают HTTP/HTTPS извне и внутренний трафик кластера.
- Проверьте правила безопасности под требования вашей организации.