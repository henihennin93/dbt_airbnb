with src_hosts as (
    select *
    from {{ ref('src_hosts')}}

)
select  host_id,
nvl(host_name,'Anonymus') as host_name,
is_superhost,
created_at,
updated_at

from src_hosts