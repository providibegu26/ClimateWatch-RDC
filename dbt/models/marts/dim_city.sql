select
    row_number() over (order by city_id) as city_key,
    city_id,
    city_name,
    province,
    latitude,
    longitude,
    source_point_id
from (
    select distinct city_id, city_name, province, latitude, longitude, source_point_id
    from {{ ref('int_climate_clean') }}
) s
