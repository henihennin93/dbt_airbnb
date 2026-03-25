select *
from {{ ref('dim_listings_cleansing') }}
where minimum_nights < 1
Limit 10