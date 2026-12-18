select
    cast(strftime(obs_date, '%Y%m%d') as integer) as date_key,
    obs_date as date_value,
    extract(day from obs_date) as day,
    extract(month from obs_date) as month,
    extract(quarter from obs_date) as quarter,
    extract(year from obs_date) as year
from (select distinct obs_date from {{ ref('int_climate_clean') }}) d
