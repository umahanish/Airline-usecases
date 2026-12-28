# The Kubernetes cluster: regional (three zones), private nodes, Dataplane V2 for network policy,
# Workload Identity Federation, secrets encrypted with our key, and the Cloud Storage FUSE driver for
# the lake mount. No GPU pool (ADR-02).

# Nodes run as their own service account with only the rights nodes need.
resource "google_service_account" "nodes" {
  account_id   = "${local.prefix}-nodes"
  display_name = "GKE nodes for ${local.prefix}"
}

resource "google_project_iam_member" "nodes" {
  for_each = toset([
    "roles/container.defaultNodeServiceAccount",
  ])
  project = var.project_id
  role    = each.value
  member  = "serviceAccount:${google_service_account.nodes.email}"
}

resource "google_container_cluster" "main" {
  name     = local.prefix
  location = var.region

  network         = google_compute_network.main.id
  subnetwork      = google_compute_subnetwork.nodes.id
  networking_mode = "VPC_NATIVE"
  ip_allocation_policy {
    cluster_secondary_range_name  = "pods"
    services_secondary_range_name = "services"
  }

  # The node pool below is the only one, so the cluster starts with no default pool. This needs
  # GKE 1.36.4 or later, which the REGULAR channel gives. The node_config here is the baseline for
  # any node GKE creates outside our pool.
  initial_node_count = 0
  node_config {
    service_account = google_service_account.nodes.email
    oauth_scopes    = ["https://www.googleapis.com/auth/cloud-platform"]
    workload_metadata_config {
      mode = "GKE_METADATA"
    }
    shielded_instance_config {
      enable_secure_boot          = true
      enable_integrity_monitoring = true
    }
  }
  resource_labels = local.labels

  master_auth {
    client_certificate_config {
      issue_client_certificate = false
    }
  }

  release_channel {
    channel = "REGULAR"
  }

  private_cluster_config {
    enable_private_nodes    = true
    enable_private_endpoint = length(var.api_authorized_cidrs) == 0
  }
  master_authorized_networks_config {
    dynamic "cidr_blocks" {
      for_each = var.api_authorized_cidrs
      content {
        cidr_block   = cidr_blocks.value
        display_name = "admin-${cidr_blocks.key}"
      }
    }
  }

  workload_identity_config {
    workload_pool = local.wi_pool
  }

  datapath_provider     = "ADVANCED_DATAPATH" # Dataplane V2 enforces NetworkPolicy
  enable_shielded_nodes = true

  database_encryption {
    state    = "ENCRYPTED"
    key_name = google_kms_crypto_key.platform.id
  }

  addons_config {
    gcs_fuse_csi_driver_config {
      enabled = true # the lake bucket as a volume (k8s/overlays/gcp/lake-volume.yaml)
    }
  }

  logging_config {
    enable_components = ["SYSTEM_COMPONENTS", "WORKLOADS", "APISERVER"]
  }
  monitoring_config {
    enable_components = ["SYSTEM_COMPONENTS"]
    managed_prometheus {
      enabled = true
    }
  }

  cost_management_config {
    enabled = true
  }

  deletion_protection = local.prod

  depends_on = [google_project_service.apis, google_kms_crypto_key_iam_member.service_agents]
}

resource "google_container_node_pool" "cpu" {
  name     = "cpu"
  cluster  = google_container_cluster.main.id
  location = var.region

  autoscaling {
    total_min_node_count = local.prod ? 3 : 1
    total_max_node_count = local.prod ? 20 : 4
  }

  management {
    auto_repair  = true
    auto_upgrade = true
  }

  upgrade_settings {
    max_surge       = 1
    max_unavailable = 0
  }

  node_config {
    machine_type    = var.cpu_machine_type
    service_account = google_service_account.nodes.email
    oauth_scopes    = ["https://www.googleapis.com/auth/cloud-platform"]
    labels          = { workload = "cpu" }

    workload_metadata_config {
      mode = "GKE_METADATA"
    }
    shielded_instance_config {
      enable_secure_boot          = true
      enable_integrity_monitoring = true
    }
  }
}
