output "id" {
  description = "Resource ID of the Azure OpenAI account."
  value       = azurerm_cognitive_account.this.id
}

output "endpoint" {
  description = "Endpoint URL of the Azure OpenAI account."
  value       = azurerm_cognitive_account.this.endpoint
}

output "primary_access_key" {
  description = "Primary access key for the Azure OpenAI account."
  value       = azurerm_cognitive_account.this.primary_access_key
  sensitive   = true
}

output "deployment_names" {
  description = "Names of the created model deployments."
  value       = [for d in azurerm_cognitive_deployment.this : d.name]
}
