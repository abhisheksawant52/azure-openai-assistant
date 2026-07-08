variable "name" {
  description = "Name of the Azure OpenAI (Cognitive) account."
  type        = string
}

variable "location" {
  description = "Azure region."
  type        = string
}

variable "resource_group_name" {
  description = "Resource group to deploy into."
  type        = string
}

variable "sku_name" {
  description = "SKU for the Cognitive account."
  type        = string
  default     = "S0"
}

variable "deployments" {
  description = "Model deployments to create on the account."
  type = list(object({
    name          = string
    model_name    = string
    model_version = string
    capacity      = number
  }))
}

variable "tags" {
  description = "Tags applied to the account."
  type        = map(string)
  default     = {}
}
