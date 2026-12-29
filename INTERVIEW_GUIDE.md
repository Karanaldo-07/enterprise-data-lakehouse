# Utility Metering Lakehouse and Tariff History · Interview guide

## 30 seconds

A utility analyst must explain why charges changed when meters were corrected after a price revision. Reconcile meter corrections with historical electricity tariffs using incremental ingestion, Parquet, DuckDB and tested dbt models. Two batches produced 1,200 meter-days, 22,382 kWh and 223,832 simulated cents. Replaying both inputs reproduced the identical report.

## Two-minute walkthrough

A local SQLite registry produces a CSV snapshot. A loopback HTTP endpoint serves rate versions and a JSON Lines feed delivers change records. Python orchestrates landing and transactional updates in DuckDB. Compressed Parquet snapshots mirror Silver and Gold. The fact grain is meter by service date. Stable integer keys identify day, meter and tariff version. Type 1 replaces site names. Type 2 uses LEAD to derive exclusive tariff end dates. dbt filters by batch before joining and replaces existing facts for revised IDs. A daily mart calculates usage changes and dense ranks.

Two batches produced 1,200 meter-days, 22,382 kWh and 223,832 simulated cents. Replaying both inputs reproduced the identical report. The second load contained 400 new readings and five day-five corrections. One corrected East reading is 21 kWh at eight cents, giving 168 cents even though the new tariff is twelve cents. Daily aggregates reconcile to the fact table. All three dbt quality queries returned no failures.

Synthetic, single-writer demonstration. Batches must arrive in order. No deletion feed, retroactive price amendments or changing meter zones. Silver and Gold commit separately. Fabric and Power BI execution remain unverified.

For a live demonstration, use this path. Switch between East, West and Both. Compare the January 16 step in the price chart with daily kWh. Download the report to inspect tied ranks. The table displays the earliest day for each of the top three ranks.

## Implementation map

- `feeds.py` generates reproducible sources. `pipeline.py` loads change batches and runs dbt.
- `models/` declares lineage and builds the star. `quality/` contains dbt assertions.
- `FABRIC.md`, `fabric.sql` and `powerbi/` describe a cloud migration and semantic model.
- `app.py` serves the API and `index.html` contains the interactive dashboard.
- `test_*.py` exercises local contracts and `.github/workflows` defines the hosted checks.

## Technical questions

**1. What operational question motivated this design?**

A utility analyst must explain why charges changed when meters were corrected after a price revision.

**2. Which observations can you use?**

Original synthetic readings, simulated registry and local rate API · MIT · no utility accounts or real price claims

**3. How does one record reach the dashboard?**

Registry and tariffs and CDC → Bronze snapshots → Silver upserts → dbt dimensions → Incremental facts → Daily Gold → Settlement explorer

**4. Why is service day insufficient for incremental filtering?**

A late correction refers to an older day. Its newer change sequence must still be processed.

**5. What defines the grain?**

One meter on one service date. A singular test rejects duplicate pairs.

**6. When should Type 1 be used?**

A spelling correction should appear everywhere without creating false history.

**7. What needs Type 2?**

A rate version determines historical charges. Overwriting it changes the meaning of old facts.

**8. Why exclude the end date?**

Adjacent prices meet at midnight. Only the new one can match the boundary.

**9. Why use integer charges?**

Whole kWh and integer cents avoid floating-point reconciliation differences in this fixture.

**10. What prevents duplicate loads?**

The imports table and silver upsert share a transaction. Committed batches are skipped.

**11. What if dbt fails after silver commits?**

Rerun the pipeline. It still invokes dbt on skipped batches. Investigate failed quality tests before consuming Gold.

**12. What does Parquet contribute?**

The snapshots are compressed, column-oriented and portable. DuckDB remains the transactional store.

**13. What does DENSE_RANK do?**

Equal usage receives equal rank and the next distinct value receives the next integer.

**14. What is the weighted rate?**

Total charge divided by total consumption. An average of row rates ignores differences in volume.

**15. What does the plan prove?**

EXPLAIN ANALYZE records operations for the filtered fact query. It does not establish a speedup.

**16. How would a backdated rate change affect processing?**

Collect all matching meter-days and reprice them even when their reading ID did not change.

**17. How should the result be interpreted?**

The second load contained 400 new readings and five day-five corrections. One corrected East reading is 21 kWh at eight cents, giving 168 cents even though the new tariff is twelve cents. Daily aggregates reconcile to the fact table. All three dbt quality queries returned no failures.

**18. Which limitation matters most?**

Synthetic, single-writer demonstration. Batches must arrive in order. No deletion feed, retroactive price amendments or changing meter zones. Silver and Gold commit separately. Fabric and Power BI execution remain unverified.

**19. How can another developer verify the result?**

Run the pipeline twice and compare report.json hashes. Compare the regenerated report with the committed snapshot and inspect test failures before accepting a change.

**20. Which follow-up would you prioritize?**

Add a retroactive price adjustment and test an affected-date rebuild.

## Reproduce the evidence

Use a clean checkout and Python 3.12. From the repository root in PowerShell run the following. Linux users can substitute `python3.12` and `.venv/bin/python`.

```powershell
python -m venv .venv
.\.venv\Scripts\python -m pip install -r requirements.txt
.\.venv\Scripts\python pipeline.py
.\.venv\Scripts\python -m pytest -q
.\.venv\Scripts\python -m uvicorn app:app --host 127.0.0.1 --port 8000
```

Open [the dashboard](http://127.0.0.1:8000) and [API docs](http://127.0.0.1:8000/docs). Use Ctrl+C to stop. Keep the server local. Rebuild from trusted sources only.
