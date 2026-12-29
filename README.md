# Utility Metering Lakehouse and Tariff History

A utility analyst must explain why charges changed when meters were corrected after a price revision.

Reconcile meter corrections with historical electricity tariffs using incremental ingestion, Parquet, DuckDB and tested dbt models.

**Measured result** — Two batches produced 1,200 meter-days, 22,382 kWh and 223,832 simulated cents. Replaying both inputs reproduced the identical report.

![Running application](dashboard.png)

## How it works

```mermaid
flowchart LR
  A0["Registry and tariffs and CDC"] --> A1["Bronze snapshots"] --> A2["Silver upserts"] --> A3["dbt dimensions"] --> A4["Incremental facts"] --> A5["Daily Gold"] --> A6["Settlement explorer"]
```

A local SQLite registry produces a CSV snapshot. A loopback HTTP endpoint serves rate versions and a JSON Lines feed delivers change records. Python orchestrates landing and transactional updates in DuckDB. Compressed Parquet snapshots mirror Silver and Gold. The fact grain is meter by service date. Stable integer keys identify day, meter and tariff version. Type 1 replaces site names. Type 2 uses LEAD to derive exclusive tariff end dates. dbt filters by batch before joining and replaces existing facts for revised IDs. A daily mart calculates usage changes and dense ranks.

**Technologies** — Python, SQLite, HTTP, JSON, CSV, DuckDB, Parquet, dbt Core, SQL, Plotly, FastAPI.

## Data and permissions

Original synthetic readings, simulated registry and local rate API · MIT · no utility accounts or real price claims

The MIT license covers original code. External inputs retain their source terms.

## Reproduce

Use a clean checkout and Python 3.12. From the repository root in PowerShell run the following. Linux users can substitute `python3.12` and `.venv/bin/python`.

```powershell
python -m venv .venv
.\.venv\Scripts\python -m pip install -r requirements.txt
.\.venv\Scripts\python pipeline.py
.\.venv\Scripts\python -m pytest -q
.\.venv\Scripts\python -m uvicorn app:app --host 127.0.0.1 --port 8000
```

Open [the dashboard](http://127.0.0.1:8000) and [API docs](http://127.0.0.1:8000/docs). Use Ctrl+C to stop. Keep the server local. Rebuild from trusted sources only.

Switch between East, West and Both. Compare the January 16 step in the price chart with daily kWh. Download the report to inspect tied ranks. The table displays the earliest day for each of the top three ranks.

Inspect [the Fabric migration and model guide](FABRIC.md) for the source-to-target map, Dataflow Gen2 outline, pipeline settings and DAX. No Fabric account is required locally. The pipeline writes .cache/utility.duckdb and Gold CSV and Parquet exports. Read target/manifest.json to explore dbt dependencies. Start in a fresh checkout for a new two-batch run.

## Interpreting the evidence

The second load contained 400 new readings and five day-five corrections. One corrected East reading is 21 kWh at eight cents, giving 168 cents even though the new tariff is twelve cents. Daily aggregates reconcile to the fact table. All three dbt quality queries returned no failures.

[Machine-readable run](report.json) · Local pytest — 5 passed with warnings treated as errors. Browser checks covered desktop interaction and narrow screen width.

**Limitations** — Synthetic, single-writer demonstration. Batches must arrive in order. No deletion feed, retroactive price amendments or changing meter zones. Silver and Gold commit separately. Fabric and Power BI execution remain unverified.

**Next experiment** — Add a retroactive price adjustment and test an affected-date rebuild.

## Repository map

- `feeds.py` generates reproducible sources. `pipeline.py` loads change batches and runs dbt.
- `models/` declares lineage and builds the star. `quality/` contains dbt assertions.
- `FABRIC.md`, `fabric.sql` and `powerbi/` describe a cloud migration and semantic model.
- `app.py` serves the API and `index.html` contains the interactive dashboard.
- `test_*.py` exercises local contracts and `.github/workflows` defines the hosted checks.

[Learning guide](LEARNING_GUIDE.md) · [Interview practice](INTERVIEW_GUIDE.md) · [Résumé guide](RESUME_GUIDE.md) · [Checks](https://github.com/Karanaldo-07/enterprise-data-lakehouse/actions)

[Karan Sampat Bise](https://github.com/Karanaldo-07) · Data Engineering Project · Personal portfolio work. AI tools supported development and documentation.
