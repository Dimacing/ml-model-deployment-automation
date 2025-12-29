output "network_id" {
  value = module.network.network_id
}

output "kubernetes_cluster_id" {
  value = module.kubernetes.cluster_id
}

output "bucket_name" {
  value = module.storage.bucket_name
}

output "logging_group_id" {
  value = module.monitoring.logging_group_id
}
