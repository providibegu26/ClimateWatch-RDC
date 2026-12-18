select
    cast(obs_date as date) as obs_date,
    city_id,
    city_name,
    province,
    latitude,
    longitude,
    source_point_id,
    temperature_avg,
    temperature_max,
    temperature_min,
    precipitation,
    humidity,
    wind_speed,
    source,
    ingestion_timestamp,
    batch_id
from bronze_climate
