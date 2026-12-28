# The network: AKS nodes, private endpoints and the PostgreSQL server each get their own subnet.
resource "azurerm_virtual_network" "main" {
  name                = "${local.prefix}-vnet"
  location            = azurerm_resource_group.main.location
  resource_group_name = azurerm_resource_group.main.name
  address_space       = [var.vnet_cidr]
  tags                = local.tags
}

resource "azurerm_subnet" "nodes" {
  name                 = "aks-nodes"
  resource_group_name  = azurerm_resource_group.main.name
  virtual_network_name = azurerm_virtual_network.main.name
  address_prefixes     = [cidrsubnet(var.vnet_cidr, 4, 0)]
}

resource "azurerm_subnet" "endpoints" {
  name                 = "private-endpoints"
  resource_group_name  = azurerm_resource_group.main.name
  virtual_network_name = azurerm_virtual_network.main.name
  address_prefixes     = [cidrsubnet(var.vnet_cidr, 8, 16)]
}

# PostgreSQL Flexible Server with VNet integration needs a subnet delegated to it.
resource "azurerm_subnet" "postgres" {
  name                 = "postgres"
  resource_group_name  = azurerm_resource_group.main.name
  virtual_network_name = azurerm_virtual_network.main.name
  address_prefixes     = [cidrsubnet(var.vnet_cidr, 8, 17)]
  delegation {
    name = "postgres"
    service_delegation {
      name    = "Microsoft.DBforPostgreSQL/flexibleServers"
      actions = ["Microsoft.Network/virtualNetworks/subnets/join/action"]
    }
  }
}

resource "azurerm_network_security_group" "subnets" {
  for_each            = toset(["nodes", "endpoints", "postgres"])
  name                = "${local.prefix}-${each.key}-nsg"
  location            = azurerm_resource_group.main.location
  resource_group_name = azurerm_resource_group.main.name
  tags                = local.tags
}

resource "azurerm_subnet_network_security_group_association" "subnets" {
  for_each = {
    nodes     = azurerm_subnet.nodes.id
    endpoints = azurerm_subnet.endpoints.id
    postgres  = azurerm_subnet.postgres.id
  }
  subnet_id                 = each.value
  network_security_group_id = azurerm_network_security_group.subnets[each.key].id
}

# Private DNS, so service names resolve to private addresses inside the VNet.
resource "azurerm_private_dns_zone" "zones" {
  for_each = {
    acr      = "privatelink.azurecr.io"
    vault    = "privatelink.vaultcore.azure.net"
    blob     = "privatelink.blob.core.windows.net"
    redis    = "privatelink.redis.azure.net"
    postgres = "${local.prefix}.private.postgres.database.azure.com"
  }
  name                = each.value
  resource_group_name = azurerm_resource_group.main.name
  tags                = local.tags
}

resource "azurerm_private_dns_zone_virtual_network_link" "zones" {
  for_each            = azurerm_private_dns_zone.zones
  name                = "${each.key}-link"
  private_dns_zone_id = each.value.id
  virtual_network_id  = azurerm_virtual_network.main.id
}

locals {
  private_endpoints = {
    acr   = { id = azurerm_container_registry.main.id, sub = "registry", zone = "acr" }
    vault = { id = azurerm_key_vault.main.id, sub = "vault", zone = "vault" }
    blob  = { id = azurerm_storage_account.lake.id, sub = "blob", zone = "blob" }
    redis = { id = azurerm_managed_redis.main.id, sub = "redisEnterprise", zone = "redis" }
  }
}

resource "azurerm_private_endpoint" "services" {
  for_each            = local.private_endpoints
  name                = "${local.prefix}-${each.key}-pe"
  location            = azurerm_resource_group.main.location
  resource_group_name = azurerm_resource_group.main.name
  subnet_id           = azurerm_subnet.endpoints.id
  tags                = local.tags

  private_service_connection {
    name                           = "${each.key}-connection"
    private_connection_resource_id = each.value.id
    subresource_names              = [each.value.sub]
    is_manual_connection           = false
  }

  private_dns_zone_group {
    name                 = "default"
    private_dns_zone_ids = [azurerm_private_dns_zone.zones[each.value.zone].id]
  }
}
