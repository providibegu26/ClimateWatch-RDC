provider "google" {
  project = var.project_id
  region  = var.region
}

resource "google_storage_bucket" "lake" {
  name                        = var.bucket_name
  location                    = var.region
  uniform_bucket_level_access = true
  force_destroy               = var.force_destroy
  versioning {
    enabled = true
  }
  lifecycle_rule {
    action {
      type = "Delete"
    }
    condition {
      age = 365
    }
  }
}

resource "google_bigquery_dataset" "warehouse" {
  dataset_id                 = var.dataset_id
  location                   = var.region
  delete_contents_on_destroy = false
}

resource "google_bigquery_table" "fact_climate" {
  dataset_id          = google_bigquery_dataset.warehouse.dataset_id
  table_id            = "fact_climate"
  deletion_protection = false

  time_partitioning {
    type  = "DAY"
    field = "obs_date"
  }

  clustering = ["city_id"]

  schema = jsonencode([
    { name = "date_key", type = "INTEGER", mode = "REQUIRED" },
    { name = "city_key", type = "INTEGER", mode = "REQUIRED" },
    { name = "obs_date", type = "DATE", mode = "REQUIRED" },
    { name = "city_id", type = "STRING", mode = "REQUIRED" },
    { name = "temperature_avg", type = "FLOAT", mode = "NULLABLE" },
    { name = "temperature_max", type = "FLOAT", mode = "NULLABLE" },
    { name = "temperature_min", type = "FLOAT", mode = "NULLABLE" },
    { name = "precipitation", type = "FLOAT", mode = "NULLABLE" },
    { name = "humidity", type = "FLOAT", mode = "NULLABLE" },
    { name = "wind_speed", type = "FLOAT", mode = "NULLABLE" },
    { name = "source", type = "STRING", mode = "NULLABLE" },
    { name = "ingestion_timestamp", type = "TIMESTAMP", mode = "NULLABLE" },
    { name = "has_missing", type = "BOOLEAN", mode = "NULLABLE" },
    { name = "season_label", type = "STRING", mode = "NULLABLE" },
    { name = "is_heavy_rain", type = "INTEGER", mode = "NULLABLE" },
    { name = "is_hot_day", type = "INTEGER", mode = "NULLABLE" }
  ])
}

resource "google_bigquery_table" "dim_city" {
  dataset_id          = google_bigquery_dataset.warehouse.dataset_id
  table_id            = "dim_city"
  deletion_protection = false
  schema = jsonencode([
    { name = "city_key", type = "INTEGER", mode = "REQUIRED" },
    { name = "city_id", type = "STRING", mode = "REQUIRED" },
    { name = "city_name", type = "STRING", mode = "REQUIRED" },
    { name = "province", type = "STRING", mode = "REQUIRED" },
    { name = "latitude", type = "FLOAT", mode = "REQUIRED" },
    { name = "longitude", type = "FLOAT", mode = "REQUIRED" },
    { name = "source_point_id", type = "STRING", mode = "NULLABLE" }
  ])
}

resource "google_bigquery_table" "dim_date" {
  dataset_id          = google_bigquery_dataset.warehouse.dataset_id
  table_id            = "dim_date"
  deletion_protection = false
  schema = jsonencode([
    { name = "date_key", type = "INTEGER", mode = "REQUIRED" },
    { name = "date_value", type = "DATE", mode = "REQUIRED" },
    { name = "day", type = "INTEGER", mode = "NULLABLE" },
    { name = "month", type = "INTEGER", mode = "NULLABLE" },
    { name = "quarter", type = "INTEGER", mode = "NULLABLE" },
    { name = "year", type = "INTEGER", mode = "NULLABLE" }
  ])
}
