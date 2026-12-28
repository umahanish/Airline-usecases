# The operational stores: Azure Managed Redis (stream, online features, gateway budgets and cache)
# and PostgreSQL Flexible Server (claims, approvals, forecasts, audit), both private.

resource "azurerm_managed_redis" "main" {
  name                      = "${local.prefix}-redis"
  location                  = azurerm_resource_group.main.location
  resource_group_name       = azurerm_resource_group.main.name
  sku_name                  = local.prod ? "Balanced_B5" : "Balanced_B0"
  high_availability_enabled = local.prod
  public_network_access     = "Disabled"
  tags                      = local.tags

  default_database {
    access_keys_authentication_enabled = true # the redis client signs in with a key; Entra ID is next (ADR-07)
    client_protocol                    = "Encrypted"
    eviction_policy                    = "NoEviction" # the stream must not be evicted
  }
}

resource "azurerm_postgresql_flexible_server" "main" {
  name                          = "${local.prefix}-postgres"
  location                      = azurerm_resource_group.main.location
  resource_group_name           = azurerm_resource_group.main.name
  version                       = var.postgres_version
  sku_name                      = local.prod ? "GP_Standard_D2ds_v5" : "B_Standard_B1ms"
  storage_mb                    = 32768
  backup_retention_days         = local.prod ? 14 : 7
  delegated_subnet_id           = azurerm_subnet.postgres.id
  private_dns_zone_id           = azurerm_private_dns_zone.zones["postgres"].id
  public_network_access_enabled = false
  zone                          = "1"
  tags                          = local.tags

  administrator_login = "airline"
  # Write-only: Terraform sends the password and never stores it in state.
  administrator_password_wo         = var.db_admin_password
  administrator_password_wo_version = var.db_admin_password_version

  authentication {
    password_auth_enabled         = true
    active_directory_auth_enabled = true
    tenant_id                     = data.azurerm_client_config.current.tenant_id
  }

  dynamic "high_availability" {
    for_each = local.prod ? [1] : []
    content {
      mode = "ZoneRedundant"
    }
  }

  depends_on = [azurerm_private_dns_zone_virtual_network_link.zones]
}

resource "azurerm_postgresql_flexible_server_database" "airline" {
  name      = "airline"
  server_id = azurerm_postgresql_flexible_server.main.id
}

resource "azurerm_postgresql_flexible_server_configuration" "tls" {
  name      = "require_secure_transport"
  server_id = azurerm_postgresql_flexible_server.main.id
  value     = "on"
}
