# Local lineage and Fabric migration design

This repository runs on DuckDB. Fabric and Power BI deployment have not been tested. The tabular model is an import definition. No PBIX is supplied.

| Source | Bronze | Silver | Gold |
|---|---|---|---|
| SQLite registry | registry.csv | meter | dim_meter |
| HTTP rate endpoint | rates.json | rates | dim_tariff |
| Reading change feed | changes.jsonl | readings | dim_day and fact_usage |

## Orchestration

1. Provision a Lakehouse in an authorized workspace. Parameterize source connection references, batch number, landing location and last successful sequence. Use managed connections. The fixture HTTP server is loopback only. Replace it with an accessible authorized feed or stage the fixture files.
2. Schedule a Fabric pipeline with concurrency one. Copy the three files to Files/bronze/{batch}/ and verify completeness. Retry transport failures twice. Send malformed rows to a quarantine table and halt promotion.
3. In Dataflow Gen2, promote CSV headers, trim registry strings, expand JSON arrays for tariff versions and type dates and whole numbers. Validate source keys, units and nonnegative values. Write staging tables. Use a notebook to MERGE the latest reading per ID into Delta and reject older batches. Apply site corrections as Type 1 and retain tariff versions by effective date.
4. Build dimensions first. Join on zone and the half-open effective dates. Rebuild the affected reading IDs, including old service dates. Require one fact per meter and day, no rate gaps and exact cents reconciliation. Save a manifest and advance the orchestration watermark only after these checks. Backdated tariff corrections require rebuilding every affected period.
5. Materialize Gold as Delta tables. Query with [fabric.sql](fabric.sql) at the [read-only SQL analytics endpoint](https://learn.microsoft.com/en-us/fabric/data-engineering/lakehouse-sql-analytics-endpoint). Keep writes in the pipeline. Local dbt SQL uses DuckDB-specific expressions and needs translation before a port.

## Report design

Inspect [model.bim](powerbi/model.bim) in a tabular model editor. Set GoldRoot to the absolute .cache/gold/ directory with trailing slash and refresh the four CSV imports. Verify many-to-one relationships from fact_usage to the day, meter and tariff keys. For Fabric, replace file partitions with authorized tables. Use single-direction filters from each dimension. Compare [DAX](powerbi/measures.dax) measures to report.json before publishing. Plot daily consumption with a zone slicer, tariff version matrix and weighted price card. Charges use fictitious currency units.

## Local optimization

The dbt fact model filters by CDC sequence before joining dimensions. A date filter would miss the day-five corrections. Inspect .cache/plan.txt for an actual EXPLAIN ANALYZE scan and target/manifest.json for dbt lineage. This small fixture supports correctness checks, not a speedup claim.
