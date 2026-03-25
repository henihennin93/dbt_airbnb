with CTE_first as(
select *
from {{ source('project1', 'reviews')}})

 SELECT
    listing_id,
    DATE AS review_date,
    reviewer_name,
    comments AS review_text,
    sentiment AS review_sentiment
FROM
    CTE_first