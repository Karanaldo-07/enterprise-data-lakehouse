{{ config(materialized='incremental', unique_key='reading_id', incremental_strategy='delete+insert') }}
-- CDC batches are monotonic. Corrections carry the latest batch number.
with changed as (
 select * from {{ source('silver','readings') }}
 {% if is_incremental() %}
 where batch > (select coalesce(max(batch),0) from {{ this }})
 {% endif %}
)
select c.reading_id, c.batch, d.day_key, m.meter_key, t.tariff_key,
       c.kwh, c.kwh*t.cents as charge_cents
from changed c
join {{ ref('dim_meter') }} m on c.meter_id+10000=m.meter_key
join {{ ref('dim_day') }} d on c.day=d.service_day
join {{ ref('dim_tariff') }} t on t.zone=m.zone and c.day>=t.starts and c.day<t.ends
