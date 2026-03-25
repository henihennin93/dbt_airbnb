select *
from {{ ref('dim_listing_w_hosts')}} s
join {{ ref('fct_reviews')}} r on s.listing_id=r.listing_id
where review_date<created_at
Limit 10