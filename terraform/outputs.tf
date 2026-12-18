output "bucket_name" {
  value = google_storage_bucket.lake.name
}

output "dataset_id" {
  value = google_bigquery_dataset.warehouse.dataset_id
}

output "fact_table" {
  value = google_bigquery_table.fact_climate.table_id
}
