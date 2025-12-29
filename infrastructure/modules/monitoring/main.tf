resource "yandex_logging_group" "mlops" {
  name      = "${var.name_prefix}-logs"
  folder_id = var.folder_id
}
