variable "name_prefix" {
  description = "Prefix applied to all resource names."
  type        = string
  default     = "aoai-assistant"
}

variable "environment" {
  description = "Deployment environment (e.g. dev, prod)."
  type        = string
  default     = "dev"
}

variable "location" {
  description = "Azure region for all resources."
  type        = string
  default     = "eastus"
}

variable "tags" {
  description = "Common tags applied to all resources."
  type        = map(string)
  default = {
    project = "azure-openai-assistant"
    owner   = "platform-team"
  }
}

variable "openai_sku_name" {
  description = "SKU for the Azure OpenAI (Cognitive) account."
  type        = string
  default     = "S0"
}

variable "openai_deployments" {
  description = "Model deployments to create on the Azure OpenAI account."
  type = list(object({
    name          = string
    model_name    = string
    model_version = string
    capacity      = number
  }))
  default = [
    {
      name          = "gpt-4o"
      model_name    = "gpt-4o"
      model_version = "2024-05-13"
      capacity      = 10
    }
  ]
}

variable "container_image" {
  description = "Fully qualified container image for the assistant service."
  type        = string
  default     = "ghcr.io/abhisheksawant52/azure-openai-assistant:latest"
}

variable "container_cpu" {
  description = "vCPU allocated to the container app."
  type        = number
  default     = 0.5
}

variable "container_memory" {
  description = "Memory allocated to the container app."
  type        = string
  default     = "1Gi"
}

variable "min_replicas" {
  description = "Minimum number of container app replicas."
  type        = number
  default     = 1
}

variable "max_replicas" {
  description = "Maximum number of container app replicas."
  type        = number
  default     = 5
}
