-- Read-only T-SQL for the SQL analytics endpoint after materializing the star in Delta
WITH daily AS (
 SELECT m.zone, d.service_day, SUM(u.kwh) AS kwh, SUM(u.charge_cents) AS cents
 FROM dbo.fact_usage u JOIN dbo.dim_day d ON d.day_key=u.day_key
 JOIN dbo.dim_meter m ON m.meter_key=u.meter_key
 GROUP BY m.zone,d.service_day
)
SELECT *,kwh-LAG(kwh) OVER(PARTITION BY zone ORDER BY service_day) AS daily_change
FROM daily ORDER BY zone,service_day;
