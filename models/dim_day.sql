select distinct cast(strftime(day,'%Y%m%d') as integer) day_key,day as service_day
from {{ source('silver','readings') }}
