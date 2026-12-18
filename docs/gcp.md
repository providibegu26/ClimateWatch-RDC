# Configuration Google Cloud (optionnelle)

Prérequis : compte GCP, facturation active, `gcloud` et `terraform` installés.

IAM minimal pour le pipeline :
- `roles/storage.objectAdmin` sur le bucket
- `roles/bigquery.dataEditor` sur le dataset
- `roles/bigquery.jobUser` sur le projet

```bash
cd terraform
cp terraform.tfvars.example terraform.tfvars
# éditer project_id et bucket_name (nom globalement unique)
terraform init
terraform plan
terraform apply
```

Puis dans `.env` :
```
CLIMATEWATCH_TARGET=gcp
GCP_PROJECT_ID=...
GCS_BUCKET=...
BQ_DATASET=climatewatch_rdc
GOOGLE_APPLICATION_CREDENTIALS=/chemin/hors-depot/sa.json
```

Destruction :
```bash
terraform destroy
```

Coûts : bucket + requêtes BigQuery. Créer un budget GCP. Ne pas committer la clé JSON.
