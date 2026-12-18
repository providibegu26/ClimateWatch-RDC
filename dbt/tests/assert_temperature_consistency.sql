select *
from {{ ref('fact_climate') }}
where temperature_max is not null
  and temperature_avg is not null
  and temperature_max < temperature_avg
union all
select *
from {{ ref('fact_climate') }}
where temperature_min is not null
  and temperature_avg is not null
  and temperature_min > temperature_avg
