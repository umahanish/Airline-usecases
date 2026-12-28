# One user-assigned identity per workload that needs cloud rights, trusted for one Kubernetes
# service account in one namespace of this cluster.
locals {
  workloads = {
    llm-gateway = { namespace = var.namespace, service_account = "llm-gateway" }
    # The SecretStore in k8s/overlays/azure names this service account in the platform's namespace.
    external-secrets = { namespace = var.namespace, service_account = "external-secrets" }
  }
}

resource "azurerm_user_assigned_identity" "workload" {
  for_each            = local.workloads
  name                = "${local.prefix}-${each.key}"
  location            = azurerm_resource_group.main.location
  resource_group_name = azurerm_resource_group.main.name
  tags                = local.tags
}

resource "azurerm_federated_identity_credential" "workload" {
  for_each                  = local.workloads
  name                      = "${each.key}-aks"
  user_assigned_identity_id = azurerm_user_assigned_identity.workload[each.key].id
  audience                  = ["api://AzureADTokenExchange"]
  issuer                    = azurerm_kubernetes_cluster.main.oidc_issuer_url
  subject                   = "system:serviceaccount:${each.value.namespace}:${each.value.service_account}"
}

# The gateway may call Claude in your Foundry resource, with its Entra ID token.
resource "azurerm_role_assignment" "gateway_foundry" {
  count                = var.foundry_account_id == "" ? 0 : 1
  scope                = var.foundry_account_id
  role_definition_name = "Cognitive Services User"
  principal_id         = azurerm_user_assigned_identity.workload["llm-gateway"].principal_id
}

# External Secrets may read the vault's secrets, nothing else.
resource "azurerm_role_assignment" "eso_secrets" {
  scope                = azurerm_key_vault.main.id
  role_definition_name = "Key Vault Secrets User"
  principal_id         = azurerm_user_assigned_identity.workload["external-secrets"].principal_id
}

# The Blob CSI driver mounts the lake with the nodes' kubelet identity (ADR-06).
resource "azurerm_role_assignment" "kubelet_lake" {
  scope                = azurerm_storage_account.lake.id
  role_definition_name = "Storage Blob Data Contributor"
  principal_id         = azurerm_kubernetes_cluster.main.kubelet_identity[0].object_id
}
