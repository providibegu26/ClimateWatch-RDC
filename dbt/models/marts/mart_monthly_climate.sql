select
    city_key,
    city_id,
    extract(year from obs_date) as year,
    extract(month from obs_date) as month,
    avg(temperature_avg) as avg_temp,
    max(temperature_max) as max_temp,
    sum(precipitation) as rainfall_total,
    sum(is_heavy_rain) as extreme_rain_days,
    sum(is_hot_day) as hot_days,
    count(*) as n_days,
    sum(case when has_missing then 1 else 0 end) as n_missing_days,
    case when count(*) >= 28 then true else false end as month_complete
from {{ ref('fact_climate') }}
group by 1, 2, 3, 4
