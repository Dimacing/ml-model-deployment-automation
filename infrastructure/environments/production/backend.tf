terraform {
  backend "s3" {
    endpoints = {
      s3 = "https://storage.yandexcloud.net"
    }
    bucket                      = "CHANGE_ME"
    region                      = "ru-central1"
    key                         = "terraform/production.tfstate"
    access_key                  = "CHANGE_ME"
    secret_key                  = "CHANGE_ME"
    skip_region_validation      = true
    skip_credentials_validation = true
    skip_requesting_account_id  = true
  }
}
