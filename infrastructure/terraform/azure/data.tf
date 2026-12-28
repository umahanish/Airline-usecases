# The image registry, the vault, and the lake (an ADLS Gen2 account) with its access logs.
resource "azurerm_container_registry" "main" {
  name                          = "${local.compact}acr"
  location                      = azurerm_resource_group.main.location
  resource_group_name           = azurerm_resource_group.main.name
  sku                           = "Premium" # private endpoints, zone redundancy, retention
  admin_enabled                 = false
  public_network_access_enabled = !local.prod # dev: hosted CI runners push over the internet
  zone_redundancy_enabled       = true
  tags                          = local.tags

  identity {
    type = "SystemAssigned"
  }
}

# DATABASE_URL and REDIS_URL go here as secrets airline-ai-database-url and airline-ai-redis-url.
# Set them from your terminal (lab 8, step 4), so they never land in Git or Terraform state.
resource "azurerm_key_vault" "main" {
  name                       = "${local.compact}-kv"
  location                   = azurerm_resource_group.main.location
  resource_group_name        = azurerm_resource_group.main.name
  tenant_id                  = data.azurerm_client_config.current.tenant_id
  sku_name                   = "standard"
  rbac_authorization_enabled = true
  purge_protection_enabled   = true
  soft_delete_retention_days = 90
  tags                       = local.tags

  network_acls {
    default_action = "Deny"
    bypass         = "AzureServices"
    ip_rules       = var.api_authorized_cidrs # so you can set the secret values from your machine
  }
}

resource "azurerm_storage_account" "lake" {
  name                              = "${local.compact}lake"
  location                          = azurerm_resource_group.main.location
  resource_group_name               = azurerm_resource_group.main.name
  account_tier                      = "Standard"
  account_replication_type          = "ZRS"
  account_kind                      = "StorageV2"
  min_tls_version                   = "TLS1_2"
  shared_access_key_enabled         = false # Entra ID only, no account keys
  public_network_access             = "Disabled"
  allow_nested_items_to_be_public   = false
  infrastructure_encryption_enabled = true
  tags                              = local.tags

  blob_properties {
    versioning_enabled = true
    delete_retention_policy {
      days = 30
    }
  }

  identity {
    type = "SystemAssigned"
  }
}

resource "azurerm_storage_container" "lake" {
  name                  = "lake"
  storage_account_id    = azurerm_storage_account.lake.id
  container_access_type = "private"
}

resource "azurerm_monitor_diagnostic_setting" "lake_blob" {
  name                       = "access-logs"
  target_resource_id         = "${azurerm_storage_account.lake.id}/blobServices/default"
  log_analytics_workspace_id = azurerm_log_analytics_workspace.main.id

  dynamic "enabled_log" {
    for_each = ["StorageRead", "StorageWrite", "StorageDelete"]
    content {
      category = enabled_log.value
    }
  }
}
