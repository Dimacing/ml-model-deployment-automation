variable "name_prefix" {
  type = string
}

variable "folder_id" {
  type = string
}

variable "network_id" {
  type = string
}

variable "subnet_ids" {
  type = list(string)
}

variable "security_group_id" {
  type = string
}

variable "zone" {
  type = string
}

variable "k8s_version" {
  type    = string
  default = null
}

variable "release_channel" {
  type    = string
  default = "STABLE"
}

variable "public_master" {
  type    = bool
  default = true
}

variable "preemptible" {
  type    = bool
  default = false
}

variable "node_nat" {
  type    = bool
  default = true
}

variable "node_disk_gb" {
  type    = number
  default = 64
}

variable "cpu_platform_id" {
  type    = string
  default = "standard-v2"
}

variable "cpu_cores" {
  type    = number
  default = 4
}

variable "cpu_memory_gb" {
  type    = number
  default = 8
}

variable "cpu_min" {
  type    = number
  default = 2
}

variable "cpu_max" {
  type    = number
  default = 6
}

variable "enable_gpu" {
  type    = bool
  default = false
}

variable "gpu_platform_id" {
  type    = string
  default = "gpu-standard-v1"
}

variable "gpu_cores" {
  type    = number
  default = 8
}

variable "gpu_memory_gb" {
  type    = number
  default = 32
}

variable "gpu_count" {
  type    = number
  default = 1
}

variable "gpu_min" {
  type    = number
  default = 0
}

variable "gpu_max" {
  type    = number
  default = 2
}
