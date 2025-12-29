# Шаблон отчета по бенчмаркам

Этот шаблон помогает фиксировать CPU/GPU бенчмарки на разных инстансах.
Заполните таблицы результатами `scripts/benchmarks/benchmark_inference.py`
и нагрузочного тестирования.

## Артефакты модели

- PyTorch: `models/model.pt`
- ONNX: `models/model.onnx`
- Quantized: `models/model_quantized.pt`

## Бенчмарки инференса

| Тип инстанса | Устройство | Batch size | Samples | Torch latency (ms) | Torch throughput (rps) | ONNX latency (ms) | ONNX throughput (rps) | Quant latency (ms) | Quant throughput (rps) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| cpu-standard-4 | cpu | 512 | 8192 | TODO | TODO | TODO | TODO | TODO | TODO |
| gpu-t4-1 | cuda | 1024 | 8192 | TODO | TODO | N/A | N/A | TODO | TODO |

## Нагрузочное тестирование (API)

| Тип инстанса | Users | RPS | P95 latency (ms) | Error rate | Примечания |
| --- | --- | --- | --- | --- | --- |
| cpu-standard-4 | 50 | TODO | TODO | TODO | TODO |

## Рекомендация

- Рекомендуемый node group: TODO
- Обоснование: TODO