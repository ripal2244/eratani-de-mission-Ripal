$lines = @(

"# Eratani — Data Engineer Technical Assessment",

"",

"## Stack",

"- Apache Airflow (orchestration)",

"- dbt (data modeling)",

"- PostgreSQL (data warehouse)",

"- Source: local CSV (`data/agriculture\_dataset.csv`)",

"",

"## How to Run",

"### 1) Start services",

"```bash",

"docker compose up -d",

"```",

"",

"### 2) Open Airflow UI",

"- http://localhost:8080",

"",

"### 3) Trigger DAG",

"- DAG: `eratani\_pipeline`",

"- Schedule: `0 6 \* \* \*` (06:00 UTC)",

"",

"## Output Tables / Validation",

"",

"### Mission 1 — Staging (idempotent)",

"```sql",

"select count(\*) from staging.agriculture\_dataset\_stg;",

"-- 50",

"```",

"",

"### Mission 2 — Fact Table",

"```sql",

"select count(\*) from public.fact\_farm\_production;",

"-- 50",

"```",

"",

"### Mission 3 — Metrics",

"```sql",

"select metric\_group, count(\*)",

"from public.agriculture\_metrics\_daily",

"group by 1",

"order by 1;",

"",

"-- by\_crop\_season: 25",

"-- top3\_crops\_by\_yield\_per\_acre: 3",

"-- top3\_irrigation\_methods\_by\_avg\_yield: 3",

"```",

"",

"## Notes",

"- dbt runs inside Airflow container.",

"- `DBT\_LOG\_PATH` and `DBT\_TARGET\_PATH` are set in the DAG to avoid permission issues."

)



$lines | Set-Content -Encoding utf8 C:\\Users\\Ripal\\airflow-dbt\\README.md



