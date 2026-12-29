-- SCD2. Half-open effective intervals avoid double charging on the change date.
select rate_id + 20000 as tariff_key, zone, cents, starts,
       lead(starts,1,date '9999-12-31') over(partition by zone order by starts) as ends
from {{ source('silver','rates') }}
