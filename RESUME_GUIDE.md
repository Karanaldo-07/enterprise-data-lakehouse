# Utility Metering Lakehouse and Tariff History

A utility analyst must explain why charges changed when meters were corrected after a price revision. Reconcile meter corrections with historical electricity tariffs using incremental ingestion, Parquet, DuckDB and tested dbt models.

## Select evidence for a personal project

- Integrated SQLite, CSV, HTTP and JSON change events into a DuckDB lakehouse with Parquet snapshots.
- Built five dbt models with incremental facts and Type 1 and Type 2 dimension handling across 1,200 meter-days.
- Reconciled 22,382 synthetic kWh using SQL tests and reproduced the same report after replay.

**Skills** — Python, SQLite, HTTP, JSON, CSV, DuckDB, Parquet, dbt Core, SQL, Plotly, FastAPI.

## Adapt for each role

- **Data Engineer** — Orchestrated replayable ingestion across three source systems.
- **BI Developer** — Designed a star with three dimensions and a four-measure tabular model definition.
- **SQL Developer** — Implemented effective-date joins and window functions in dbt.

## Verification

Two batches produced 1,200 meter-days, 22,382 kWh and 223,832 simulated cents. Replaying both inputs reproduced the identical report. Synthetic, single-writer demonstration. Batches must arrive in order. No deletion feed, retroactive price amendments or changing meter zones. Silver and Gold commit separately. Fabric and Power BI execution remain unverified.

Reproduce the [benchmark](report.json) before quoting the result. Avoid claims about paid employment or production impact.

[GitHub repository](https://github.com/Karanaldo-07/enterprise-data-lakehouse)
