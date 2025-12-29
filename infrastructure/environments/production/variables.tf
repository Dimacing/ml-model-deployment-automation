variable "cloud_id" {
  type = string
}

variable "folder_id" {
  type = string
}

variable "zone" {
  type    = string
  default = "ru-central1-a"
}

variable "project" {
  type    = string
  default = "credit-scoring"
}

variable "environment" {
  type    = string
  default = "production"
}

variable "network_cidr" {
  type    = string
  default = "10.20.0.0/16"
}

variable "subnets" {
  type = list(object({
    name           = string
    zone           = string
    v4_cidr_blocks = list(string)
  }))
}

variable "bucket_name" {
  type = string
}

variable "service_account_key_file" {
  type = string
}

variable "storage_access_key" {
  type = string
}

variable "storage_secret_key" {
  type = string
}

variable "public_master" {
  type    = bool
  default = false
}

variable "preemptible" {
  type    = bool
  default = false
}

variable "enable_gpu" {
  type    = bool
  default = true
}

variable "cpu_min" {
  type    = number
  default = 3
}

variable "cpu_max" {
  type    = number
  default = 10
}

variable "gpu_min" {
  type    = number
  default = 1
}

variable "gpu_max" {
  type    = number
  default = 2
}
