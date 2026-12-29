select r.reading_id
from {{ source('silver','readings') }} r
full join {{ ref('fact_usage') }} f using(reading_id)
left join {{ ref('dim_tariff') }} t using(tariff_key)
left join {{ ref('dim_day') }} d using(day_key)
left join {{ ref('dim_meter') }} m using(meter_key)
where f.reading_id is null or r.reading_id is null or t.cents is null
or d.service_day is distinct from r.day or m.zone is distinct from t.zone
or f.kwh<>r.kwh or f.charge_cents<>r.kwh*t.cents
or r.day<t.starts or r.day>=t.ends
