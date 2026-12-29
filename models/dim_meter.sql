-- SCD1. Site names are corrected in place in silver.
select meter_id + 10000 as meter_key, zone, site
from {{ source('silver','meter') }}
