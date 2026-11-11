terraform {
  required_version = ">= 1.6.0"
}

variable "plant_id" {
  type        = string
  description = "Synthetic plant id. This module is not applied."
  default     = "SYN-PLANT-HARBOR"
}

output "plant_id" {
  value = var.plant_id
}
