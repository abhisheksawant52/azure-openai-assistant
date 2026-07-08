terraform {
  required_version = ">= 1.6.0"

  required_providers {
    azurerm = {
      source  = "hashicorp/azurerm"
      version = "~> 3.116"
    }
    random = {
      source  = "hashicorp/random"
      version = "~> 3.6"
    }
  }

  # Remote state backend. Uncomment and supply values (or use partial
  # configuration via `terraform init -backend-config=...`) for shared state.
  # backend "azurerm" {
  #   resource_group_name  = "rg-tfstate"
  #   storage_account_name = "sttfstateaoai"
  #   container_name       = "tfstate"
  #   key                  = "azure-openai-assistant.tfstate"
  # }
}
