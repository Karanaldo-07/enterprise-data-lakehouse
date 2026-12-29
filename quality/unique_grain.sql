select meter_key,day_key from {{ ref('fact_usage') }}
group by 1,2 having count(*)<>1
