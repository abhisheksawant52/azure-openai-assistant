output "resource_group_name" {
  description = "Name of the created resource group."
  value       = azurerm_resource_group.this.name
}

output "openai_endpoint" {
  description = "Azure OpenAI account endpoint."
  value       = module.openai.endpoint
}

output "openai_deployment_names" {
  description = "Names of the created model deployments."
  value       = module.openai.deployment_names
}

output "key_vault_uri" {
  description = "URI of the Key Vault holding service secrets."
  value       = azurerm_key_vault.this.vault_uri
}

output "container_app_fqdn" {
  description = "Public FQDN of the assistant Container App."
  value       = azurerm_container_app.this.ingress[0].fqdn
}
