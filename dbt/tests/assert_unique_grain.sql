select city_id, obs_date, count(*) as n
from {{ ref('fact_climate') }}
group by 1, 2
having count(*) > 1
