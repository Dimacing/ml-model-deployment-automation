output "network_id" {
  value = yandex_vpc_network.this.id
}

output "subnet_ids" {
  value = [for subnet in yandex_vpc_subnet.this : subnet.id]
}

output "security_group_id" {
  value = yandex_vpc_security_group.k8s.id
}
