select * from {{ ref('dim_tariff') }} where starts>=ends or cents<=0
