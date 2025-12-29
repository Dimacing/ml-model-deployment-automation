variable "name_prefix" {
  type = string
}

variable "network_cidr" {
  type = string
}

variable "subnets" {
  type = list(object({
    name           = string
    zone           = string
    v4_cidr_blocks = list(string)
  }))
}
