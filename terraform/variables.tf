variable "project_id" {
  type        = string
  description = "ID du projet Google Cloud"
}

variable "region" {
  type        = string
  description = "Région GCP"
  default     = "europe-west1"
}

variable "bucket_name" {
  type        = string
  description = "Nom globalement unique du bucket Data Lake"
}

variable "dataset_id" {
  type        = string
  description = "Dataset BigQuery"
  default     = "climatewatch_rdc"
}

variable "force_destroy" {
  type        = bool
  description = "Autorise la destruction du bucket même s'il contient des objets (dev uniquement)"
  default     = false
}
