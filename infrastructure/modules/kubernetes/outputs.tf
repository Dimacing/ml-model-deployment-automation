output "cluster_id" {
  value = yandex_kubernetes_cluster.this.id
}

output "cluster_name" {
  value = yandex_kubernetes_cluster.this.name
}

output "cpu_node_group_id" {
  value = yandex_kubernetes_node_group.cpu.id
}

output "gpu_node_group_id" {
  value = try(yandex_kubernetes_node_group.gpu[0].id, null)
}
