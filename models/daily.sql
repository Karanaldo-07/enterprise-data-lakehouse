with rollup as (
 select m.zone,d.service_day,sum(f.kwh) kwh,sum(charge_cents) cents
 from {{ ref('fact_usage') }} f
 join {{ ref('dim_day') }} d using(day_key)
 join {{ ref('dim_meter') }} m using(meter_key)
 group by 1,2
)
select *, kwh-lag(kwh) over(partition by zone order by service_day) delta,
 dense_rank() over(partition by zone order by kwh desc) peak_rank
from rollup
