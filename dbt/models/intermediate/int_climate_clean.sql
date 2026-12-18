select
    *,
    case
        when temperature_avg is null
          or temperature_max is null
          or temperature_min is null
          or precipitation is null
          or humidity is null
          or wind_speed is null
        then true else false
    end as has_missing
from {{ ref('stg_climate') }}
where obs_date is not null
  and city_id is not null
qualify row_number() over (partition by city_id, obs_date order by ingestion_timestamp desc) = 1
