variable "environment" {
  type = string
  validation {
    condition     = contains(["dev", "prod", "shared"], var.environment)
    error_message = "Choose dev, prod, or shared."
  }
}

variable "location" {
  type    = string
  default = "westeurope"
}

variable "owner_tag" {
  type    = string
  default = "phoenix-engineering"
}

variable "suffix" {
  type = string
  validation {
    condition     = can(regex("^[a-z0-9]{4,9}$", var.suffix))
    error_message = "Use a unique 4 to 9 character lowercase alphanumeric suffix."
  }
}

variable "enable_metered_services" {
  type        = bool
  default     = false
  description = "Enables Azure Firewall, VPN Gateway, Resolver, Private Endpoint and Log Analytics. Never enable on a live account without written spend approval."
}

variable "office_peers" {
  type    = map(object({ public_ip = string, bgp_ip = string, asn = number }))
  default = {}
  validation {
    condition     = length(var.office_peers) == 0 || toset(keys(var.office_peers)) == toset(["primary", "secondary"])
    error_message = "Provide both independent office peers, named primary and secondary, or neither."
  }
}

variable "office_psks" {
  type      = map(string)
  sensitive = true
  default   = {}
}
