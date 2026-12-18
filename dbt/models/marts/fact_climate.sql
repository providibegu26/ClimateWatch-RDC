select
    d.date_key,
    c.city_key,
    s.obs_date,
    s.city_id,
    s.temperature_avg,
    s.temperature_max,
    s.temperature_min,
    s.precipitation,
    s.humidity,
    s.wind_speed,
    s.source,
    s.ingestion_timestamp,
    s.has_missing,
    case when s.precipitation >= 20 then 1 else 0 end as is_heavy_rain,
    case when s.temperature_max >= 32 then 1 else 0 end as is_hot_day
from {{ ref('int_climate_clean') }} s
join {{ ref('dim_city') }} c on c.city_id = s.city_id
join {{ ref('dim_date') }} d on d.date_value = s.obs_date
