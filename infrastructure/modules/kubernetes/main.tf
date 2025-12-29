resource "yandex_iam_service_account" "cluster" {
  name = "${var.name_prefix}-k8s-cluster"
}

resource "yandex_iam_service_account" "nodes" {
  name = "${var.name_prefix}-k8s-nodes"
}

resource "yandex_resourcemanager_folder_iam_member" "cluster_editor" {
  folder_id = var.folder_id
  role      = "editor"
  member    = "serviceAccount:${yandex_iam_service_account.cluster.id}"
}

resource "yandex_resourcemanager_folder_iam_member" "nodes_editor" {
  folder_id = var.folder_id
  role      = "editor"
  member    = "serviceAccount:${yandex_iam_service_account.nodes.id}"
}

resource "yandex_kubernetes_cluster" "this" {
  name       = "${var.name_prefix}-cluster"
  network_id = var.network_id
  release_channel = var.release_channel

  master {
    version   = var.k8s_version
    public_ip = var.public_master

    master_location {
      zone      = var.zone
      subnet_id = var.subnet_ids[0]
    }

    security_group_ids = [var.security_group_id]
  }

  service_account_id      = yandex_iam_service_account.cluster.id
  node_service_account_id = yandex_iam_service_account.nodes.id

  network_policy_provider = "CALICO"
}

resource "yandex_kubernetes_node_group" "cpu" {
  cluster_id = yandex_kubernetes_cluster.this.id
  name       = "${var.name_prefix}-cpu-nodes"

  allocation_policy {
    location {
      zone = var.zone
    }
  }

  instance_template {
    platform_id = var.cpu_platform_id

    resources {
      memory = var.cpu_memory_gb
      cores  = var.cpu_cores
    }

    boot_disk {
      type = "network-ssd"
      size = var.node_disk_gb
    }

    scheduling_policy {
      preemptible = var.preemptible
    }

    network_interface {
      nat                = var.node_nat
      subnet_ids         = [var.subnet_ids[0]]
      security_group_ids = [var.security_group_id]
    }
  }

  scale_policy {
    auto_scale {
      min     = var.cpu_min
      max     = var.cpu_max
      initial = var.cpu_min
    }
  }
}

resource "yandex_kubernetes_node_group" "gpu" {
  count      = var.enable_gpu ? 1 : 0
  cluster_id = yandex_kubernetes_cluster.this.id
  name       = "${var.name_prefix}-gpu-nodes"

  allocation_policy {
    location {
      zone = var.zone
    }
  }

  instance_template {
    platform_id = var.gpu_platform_id

    resources {
      memory = var.gpu_memory_gb
      cores  = var.gpu_cores
      gpus   = var.gpu_count
    }

    boot_disk {
      type = "network-ssd"
      size = var.node_disk_gb
    }

    scheduling_policy {
      preemptible = var.preemptible
    }

    network_interface {
      nat                = var.node_nat
      subnet_ids         = [var.subnet_ids[0]]
      security_group_ids = [var.security_group_id]
    }

    labels = {
      "accelerator" = "gpu"
    }
  }

  scale_policy {
    auto_scale {
      min     = var.gpu_min
      max     = var.gpu_max
      initial = var.gpu_min
    }
  }
}
