resource "yandex_storage_bucket" "mlops" {
  bucket     = var.bucket_name
  max_size   = var.max_size
  anonymous_access_flags {
    read = false
    list = false
  }
  versioning {
    enabled = true
  }
}
