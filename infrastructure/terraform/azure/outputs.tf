output "kubeconfig_command" {
  value = "az aks get-credentials --resource-group ${azurerm_resource_group.main.name} --name ${azurerm_kubernetes_cluster.main.name} && kubelogin convert-kubeconfig -l azurecli"
}

output "registry" {
  value = azurerm_container_registry.main.login_server
}

output "lake" {
  description = "For k8s/overlays/azure/lake-volume.yaml."
  value = {
    resource_group = azurerm_resource_group.main.name
    account        = azurerm_storage_account.lake.name
    container      = azurerm_storage_container.lake.name
    kubelet_client = azurerm_kubernetes_cluster.main.kubelet_identity[0].client_id
  }
}

output "workload_client_ids" {
  description = "REPLACE_GATEWAY_CLIENT_ID and REPLACE_ESO_CLIENT_ID in k8s/overlays/azure."
  value       = { for k, v in azurerm_user_assigned_identity.workload : k => v.client_id }
}

output "vault_name" {
  value = azurerm_key_vault.main.name
}

output "postgres_host" {
  value = azurerm_postgresql_flexible_server.main.fqdn
}

output "redis_host" {
  description = "For REDIS_URL: rediss://:<access key>@<host>:10000/0. Get the key with az redisenterprise database list-keys."
  value       = azurerm_managed_redis.main.hostname
}
