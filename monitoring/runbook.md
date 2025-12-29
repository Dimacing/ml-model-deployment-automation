# Runbook для инцидентов - Credit Scoring API

## Симптомы

- Алерт о высокой доле ошибок
- Алерт о высокой латентности
- Алерт о рестартах подов

## Быстрые проверки

1. Статус деплоя:
   `kubectl rollout status deployment/credit-scoring-api`
2. Поды и логи:
   `kubectl get pods -l app.kubernetes.io/name=credit-scoring-api`
   `kubectl logs deployment/credit-scoring-api --tail=200`
3. Проверка артефактов модели в контейнере:
   `kubectl exec -it deploy/credit-scoring-api -- ls /app/models`

## Митигация

- Временно увеличить реплики:
  `kubectl scale deploy/credit-scoring-api --replicas=4`
- Откат на предыдущую версию:
  `kubectl rollout undo deployment/credit-scoring-api`
- Снизить нагрузку, уменьшив вес canary ingress до 0.

## Чек-лист причин

- Отсутствует или поврежден файл модели
- DVC pull не настроен в сборке образа
- Высокий CPU/memory throttling
- Дрифт данных приводит к нестабильным предсказаниям

## Действия после инцидента

- Обновить `reports/benchmarks/benchmark_report.md`
- Добавить тесты для выявленного сценария
- Зафиксировать изменения в release notes