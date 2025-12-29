provider "yandex" {
  cloud_id                  = var.cloud_id
  folder_id                 = var.folder_id
  zone                      = var.zone
  service_account_key_file  = var.service_account_key_file
  storage_access_key        = var.storage_access_key
  storage_secret_key        = var.storage_secret_key
}

locals {
  name_prefix = "${var.project}-${var.environment}"
}

module "network" {
  source       = "../../modules/network"
  name_prefix  = local.name_prefix
  network_cidr = var.network_cidr
  subnets      = var.subnets
}

module "storage" {
  source      = "../../modules/storage"
  bucket_name = var.bucket_name
}

module "kubernetes" {
  source            = "../../modules/kubernetes"
  name_prefix       = local.name_prefix
  folder_id         = var.folder_id
  network_id        = module.network.network_id
  subnet_ids        = module.network.subnet_ids
  security_group_id = module.network.security_group_id
  zone              = var.zone
  public_master     = var.public_master
  preemptible       = var.preemptible
  enable_gpu        = var.enable_gpu
  cpu_min           = var.cpu_min
  cpu_max           = var.cpu_max
  gpu_min           = var.gpu_min
  gpu_max           = var.gpu_max
}

module "monitoring" {
  source      = "../../modules/monitoring"
  name_prefix = local.name_prefix
  folder_id   = var.folder_id
}
